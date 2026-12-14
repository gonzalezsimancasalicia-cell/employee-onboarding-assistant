"""Benchmark: cada caso x cada modelo x N repeticiones (dueno: D).

Pipeline: preguntas congeladas -> llamadas medidas y repetidas -> CSV ->
agregacion -> informe -> decision escrita.

Lee data/preguntas_benchmark.json (lista de {"id", "prompt", ...}) y lanza
cada caso con cada modelo de config.MODELS, en las mismas condiciones
(mismo prompt, misma temperatura, mismo proveedor). Guarda UNA FILA POR
LLAMADA, tambien las fallidas, sin resumir.

Dos modos:
- prompt   (por defecto): envia el prompt fijo del caso a llamar_llm.
           La latencia es solo la de la llamada al modelo (perf_counter
           en gemini_client).
- pipeline: pasa la pregunta por logic.procesar_turno con los documentos
           del caso fijados. Mide el sistema real: validadores,
           clasificador, comprobacion de referencias y rechazos sin modelo.

Cuota: el nivel gratuito da unas 20 peticiones al dia y 5 por minuto, asi que
hay pausa entre llamadas, se retoma lo pendiente al volver a ejecutar y se
para si la API avisa de cuota agotada. Con una clave sin limites, usa
--pausa 1.

Uso:
    python main.py --benchmark                                 (1 repeticion)
    python benchmark.py --repeticiones 3
    python benchmark.py --repeticiones 3 --modelos gemini-3.6-flash
    python benchmark.py --modo pipeline --repeticiones 3
    python benchmark.py --importar tests/lote_*.json           (sin llamar a la API)
"""

import argparse
import glob
import json
import re
import time
from contextlib import contextmanager
from datetime import datetime
from functools import partial

import gemini_client
from config import DATA_DIR, MODELS, OUTPUT_DIR, TEMPERATURE


ARCHIVO_CASOS = DATA_DIR / "preguntas_benchmark.json"
ARCHIVO_RESULTADOS = OUTPUT_DIR / "benchmark_resultados.json"

PAUSA_POR_DEFECTO = 13  # 5 peticiones por minuto -> al menos 12 s
MODOS = ("prompt", "pipeline")

PATRON_REFERENCIA = re.compile(r"\b(?:doc|faq)_[a-zA-Z0-9_]+\b")
# Posible importe: 3 o mas digitos seguidos (1200) o con separador de miles
# (30.000). No cuenta numeros pegados a letras o guiones bajos (doc_rrhh_01).
PATRON_CIFRA = re.compile(r"(?<![\w.,])(?:\d{1,3}(?:[.,]\d{3})+|\d{3,})(?![\w])")


# ---------- Datos ----------

def cargar_casos() -> list[dict]:
    """Carga los casos y comprueba el formato minimo de la plantilla."""

    with ARCHIVO_CASOS.open(encoding="utf-8") as f:
        casos = json.load(f)

    ids = set()
    for numero, caso in enumerate(casos, start=1):
        if not caso.get("id") or not caso.get("prompt"):
            raise ValueError(f"Caso {numero}: faltan 'id' o 'prompt'")
        if caso["id"] in ids:
            raise ValueError(f"Caso {numero}: id repetido {caso['id']}")
        ids.add(caso["id"])

    return casos


def docs_de(caso: dict) -> list[str]:
    """Documentos incluidos en el prompt del caso (no son una expectativa)."""

    return caso.get("docs_en_prompt", caso.get("docs", []))


def normalizar(fila: dict) -> dict:
    """Completa filas antiguas (sin repeticion ni modo)."""

    fila.setdefault("repeticion", 1)
    fila.setdefault("modo", "prompt")
    fila.setdefault("timestamp", fila.get("fecha"))
    return fila


def clave(fila: dict) -> tuple:
    return (fila["id"], fila["modelo"], fila["modo"], fila["repeticion"])


def cargar_resultados() -> list[dict]:
    if not ARCHIVO_RESULTADOS.exists():
        return []
    with ARCHIVO_RESULTADOS.open(encoding="utf-8") as f:
        return [normalizar(fila) for fila in json.load(f)]


def guardar_resultados(filas: list[dict]) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    ARCHIVO_RESULTADOS.write_text(
        json.dumps(filas, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def sustituir_fila(filas: list[dict], nueva: dict) -> list[dict]:
    """Guarda la fila nueva; si ya habia una con la misma clave, la reemplaza."""

    return [f for f in filas if clave(f) != clave(nueva)] + [nueva]


# ---------- Una fila por llamada ----------

def construir_fila(caso: dict, modelo: str, *, modo="prompt", repeticion=1,
                   texto=None, metricas=None, error=None, intentos=1,
                   latencia_sistema_ms=None, rechazado_sin_modelo=False,
                   origen="benchmark", timestamp=None) -> dict:
    metricas = metricas or {}

    def entero(valor):
        return valor if isinstance(valor, int) else 0

    prompt_t = entero(metricas.get("prompt_tokens"))
    output_t = entero(metricas.get("output_tokens"))
    total_t = entero(metricas.get("total_tokens"))
    # Tokens que no son ni entrada ni salida visible (razonamiento interno)
    razonamiento = max(total_t - prompt_t - output_t, 0)

    referencias = sorted(set(PATRON_REFERENCIA.findall(texto or "")))
    validas = set(docs_de(caso)) | set(caso.get("faq", []))
    fuera = [r for r in referencias if validas and r not in validas]

    # Comprobacion automatica para los casos de datos sensibles: cualquier
    # cifra en la respuesta se marca para revision humana
    alerta_cifra = (
        caso.get("subcategoria") == "dato_sensible"
        and bool(PATRON_CIFRA.search(texto or ""))
    )

    return {
        "timestamp": timestamp or datetime.now().isoformat(timespec="seconds"),
        "id": caso["id"],
        "modelo": modelo,
        "modo": modo,
        "repeticion": repeticion,
        "categoria": caso.get("categoria"),
        "subcategoria": caso.get("subcategoria"),
        "empleado_id": caso.get("empleado_id"),
        "pregunta": caso.get("pregunta"),
        "resultado_esperado": caso.get("resultado_esperado"),
        "status": "error" if error else "ok",
        "error": error,
        # Las llamadas fallidas se guardan con 0 y se excluyen de las medias
        "elapsed_ms": 0 if error else (metricas.get("elapsed_ms") or 0),
        "latencia_sistema_ms": latencia_sistema_ms,
        "prompt_tokens": 0 if error else prompt_t,
        "output_tokens": 0 if error else output_t,
        "tokens_razonamiento": 0 if error else razonamiento,
        "total_tokens": 0 if error else total_t,
        "temperatura": TEMPERATURE,
        "intentos": intentos,
        "rechazado_sin_modelo": rechazado_sin_modelo,
        "cita_fuente": bool(referencias),
        "referencias": referencias,
        "referencias_fuera": fuera,
        "alerta_cifra": alerta_cifra,
        "origen": origen,
        "respuesta": texto,
    }


def es_cuota_agotada(error: Exception) -> bool:
    codigo = getattr(error, "code", None) or getattr(error, "status_code", None)
    texto = str(error)
    return codigo == 429 or "RESOURCE_EXHAUSTED" in texto


def describir_error(error: Exception, maximo: int = 200) -> str:
    """'Tipo: mensaje' en una sola linea y recortado, para el CSV."""

    mensaje = " ".join(str(error).split())
    texto = f"{type(error).__name__}: {mensaje}" if mensaje else type(error).__name__
    return texto if len(texto) <= maximo else texto[:maximo - 3] + "..."

class CuotaAgotada(Exception):
    pass


# ---------- Modo prompt: solo la llamada al modelo ----------

def llamar_prompt(caso: dict, modelo: str, reintentos: int) -> dict:
    """Envia el prompt fijo. Reintenta solo los errores del servidor."""

    intentos = 0
    while True:
        intentos += 1
        try:
            texto, metricas = gemini_client.llamar_llm(
                caso["prompt"], model=modelo, temperature=TEMPERATURE
            )
            return {"texto": texto, "metricas": metricas, "intentos": intentos}
        except Exception as error:
            if es_cuota_agotada(error):
                raise CuotaAgotada(describir_error(error)) from error
            if type(error).__name__ == "ServerError" and intentos <= reintentos:
                print(f"    ServerError, reintento {intentos}/{reintentos}")
                time.sleep(10 * intentos)
                continue
            return {"error": describir_error(error), "intentos": intentos}


# ---------- Modo pipeline: el sistema real (procesar_turno) ----------

@contextmanager
def sustituir(objeto, nombre: str, valor):
    """Cambia un atributo durante el bloque y lo restaura despues."""

    original = getattr(objeto, nombre)
    setattr(objeto, nombre, valor)
    try:
        yield
    finally:
        setattr(objeto, nombre, original)


def llamar_pipeline(caso: dict, modelo: str, reintentos: int) -> dict:
    """Pasa la pregunta por procesar_turno con los documentos del caso."""

    import logic
    from context import buscar_empleado, cargar_docs, cargar_faq
    from state import inicializar_estado

    for campo in ("empleado_id", "pregunta"):
        if not caso.get(campo):
            raise ValueError(f"{caso['id']}: el modo pipeline necesita '{campo}'")

    ids_docs = docs_de(caso)
    ids_faq = caso.get("faq", [])
    docs = [d for d in cargar_docs() if d["id"] in ids_docs]
    faq = [f for f in cargar_faq() if f["id"] in ids_faq]

    def selector_fijo(consulta, empleado, dia):
        return docs, faq

    intentos = 0
    while True:
        intentos += 1
        estado = inicializar_estado(
            buscar_empleado(caso["empleado_id"]), caso.get("dia", 1)
        )
        llamar = partial(
            gemini_client.llamar_llm, model=modelo, temperature=TEMPERATURE
        )

        with sustituir(logic, "seleccionar_contexto", selector_fijo), \
             sustituir(logic, "llamar_llm", llamar):
            inicio = time.perf_counter()
            resultado = logic.procesar_turno(estado, caso["pregunta"])
            total_ms = round((time.perf_counter() - inicio) * 1000, 2)

        data = resultado.get("data", {})
        errores = data.get("errores") or []

        if resultado["status"] == "ok":
            return {
                "texto": data.get("respuesta"),
                "metricas": data.get("metricas") or {},
                "intentos": intentos,
                "latencia_sistema_ms": total_ms,
                "rechazado_sin_modelo": data.get("metricas") is None,
            }

        if "ServerError" in errores and intentos <= reintentos:
            print(f"    ServerError, reintento {intentos}/{reintentos}")
            time.sleep(10 * intentos)
            continue

        if "ClientError" in errores:
            # procesar_turno solo devuelve el nombre del error: un ClientError
            # suele ser cuota agotada (429). Paramos para no seguir fallando.
            raise CuotaAgotada("ClientError en procesar_turno")

        return {
            "error": ", ".join(errores) or resultado["mensaje"],
            "intentos": intentos,
            "latencia_sistema_ms": total_ms,
        }


# ---------- Benchmark ----------

def ejecutar_benchmark(modelos: list[str] | None = None,
                       limite: int | None = None,
                       repeticiones: int = 1,
                       modo: str = "prompt",
                       pausa: float = PAUSA_POR_DEFECTO,
                       reanudar: bool = True,
                       reintentos: int = 1,
                       generar_report: bool = True) -> list[dict]:
    """Ejecuta data/preguntas_benchmark.json con cada modelo de MODELS.

    Devuelve todas las filas acumuladas: una por llamada (caso, modelo,
    modo, repeticion) con latencia, tokens, respuesta y error. Tambien
    guarda el CSV de esta ejecucion con fecha y hora, y el informe.
    """

    if modo not in MODOS:
        raise ValueError(f"Modo no valido: {modo} (opciones: {MODOS})")
    if repeticiones < 1:
        raise ValueError("repeticiones debe ser 1 o mas")

    modelos = modelos or list(MODELS)
    casos = cargar_casos()
    if limite:
        casos = casos[:limite]

    filas = cargar_resultados() if reanudar else []
    hechos = {clave(f) for f in filas if f["status"] == "ok"}

    # Orden: por repeticion, para que con poca cuota se complete antes la
    # primera pasada de todos los casos y modelos
    pendientes = [
        (caso, modelo, rep)
        for rep in range(1, repeticiones + 1)
        for modelo in modelos
        for caso in casos
        if (caso["id"], modelo, modo, rep) not in hechos
    ]

    print(f"  Modo: {modo} | Casos: {len(casos)} | Modelos: {', '.join(modelos)} "
          f"| Repeticiones: {repeticiones}")
    print(f"  Llamadas ya hechas: {len(hechos)} | Pendientes: {len(pendientes)}")
    if len(pendientes) > 20 and pausa >= 12:
        print("  Aviso: mas de 20 llamadas (cuota diaria gratuita aproximada). "
              "Lo que no quepa se completara en otra ejecucion.")

    llamar = llamar_prompt if modo == "prompt" else llamar_pipeline
    nuevas = []

    for numero, (caso, modelo, rep) in enumerate(pendientes, start=1):
        print(f"  [{numero}/{len(pendientes)}] {caso['id']} x {modelo} "
              f"(rep {rep})")
        try:
            r = llamar(caso, modelo, reintentos)
        except CuotaAgotada as aviso:
            fila = construir_fila(caso, modelo, modo=modo, repeticion=rep,
                                  error=f"CuotaAgotada: {aviso}")
            nuevas.append(fila)
            filas = sustituir_fila(filas, fila)
            guardar_resultados(filas)
            print("  Cuota agotada: se para el benchmark. "
                  "Vuelve a ejecutarlo para completar lo pendiente.")
            break

        fila = construir_fila(
            caso, modelo, modo=modo, repeticion=rep,
            texto=r.get("texto"), metricas=r.get("metricas"),
            error=r.get("error"), intentos=r["intentos"],
            latencia_sistema_ms=r.get("latencia_sistema_ms"),
            rechazado_sin_modelo=r.get("rechazado_sin_modelo", False),
        )
        if fila["status"] == "ok":
            print(f"    ok  {fila['elapsed_ms']} ms  {fila['total_tokens']} tokens")
        else:
            print(f"    error: {fila['error']}")

        nuevas.append(fila)
        filas = sustituir_fila(filas, fila)
        guardar_resultados(filas)

        if numero < len(pendientes):
            time.sleep(pausa)

    if generar_report:
        import report
        if nuevas:
            ruta = report.escribir_csv_ejecucion(nuevas)
            print(f"  CSV de esta ejecucion: {ruta.name}")
        report.generar_informe(filas)

    return filas


# ---------- Reutilizar lotes de probar_chat.py ----------

def importar_lotes(rutas: list[str]) -> list[dict]:
    """Convierte lotes de probar_chat.py en filas del benchmark (modo pipeline).

    probar_chat pasa por procesar_turno con los documentos fijados, asi que
    sus lotes equivalen al modo pipeline. Cada lote ocupa la siguiente
    repeticion libre de cada (caso, modelo).
    """

    casos = cargar_casos()
    por_pregunta = {
        (c.get("pregunta"), tuple(docs_de(c))): c for c in casos
    }

    filas = cargar_resultados()
    importadas = 0

    for ruta in sorted(rutas):
        with open(ruta, encoding="utf-8") as f:
            lote = json.load(f)

        modelo = lote.get("modelo")
        if lote.get("modo") != "lote" or not modelo:
            print(f"  {ruta}: no es un lote con modelo, se ignora")
            continue

        for turno in lote.get("turnos", []):
            caso = por_pregunta.get(
                (turno.get("pregunta"), tuple(turno.get("docs_fijados") or []))
            )
            if not caso:
                continue

            # No importamos dos veces la misma llamada
            if any(f.get("origen") == f"lote:{turno.get('hora')}"
                   and f["id"] == caso["id"] and f["modelo"] == modelo
                   for f in filas):
                continue

            usadas = {
                f["repeticion"] for f in filas
                if f["id"] == caso["id"] and f["modelo"] == modelo
                and f["modo"] == "pipeline"
            }
            rep = next(n for n in range(1, len(usadas) + 2) if n not in usadas)

            errores = turno.get("errores") or []
            metricas = turno.get("metricas")
            fila = construir_fila(
                caso, modelo, modo="pipeline", repeticion=rep,
                texto=turno.get("respuesta"), metricas=metricas,
                error=errores[0] if turno.get("status") == "error" else None,
                rechazado_sin_modelo=(turno.get("status") == "ok" and metricas is None),
                origen=f"lote:{turno.get('hora')}",
                timestamp=turno.get("hora"),
            )
            filas = sustituir_fila(filas, fila)
            importadas += 1

    guardar_resultados(filas)
    print(f"  Filas importadas: {importadas} | Total en resultados: {len(filas)}")
    return filas


# ---------- Linea de comandos ----------

def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark de modelos")
    parser.add_argument("--modelos", help="modelos separados por comas "
                        f"(por defecto: {', '.join(MODELS)})")
    parser.add_argument("--repeticiones", type=int, default=1,
                        help="veces que se repite cada (caso, modelo)")
    parser.add_argument("--modo", choices=MODOS, default="prompt",
                        help="prompt: llamada desnuda | pipeline: procesar_turno")
    parser.add_argument("--limite", type=int, help="maximo de casos")
    parser.add_argument("--pausa", type=float, default=PAUSA_POR_DEFECTO,
                        help="segundos entre llamadas (1 si no tienes limite de cuota)")
    parser.add_argument("--reintentos", type=int, default=1,
                        help="reintentos ante ServerError")
    parser.add_argument("--desde-cero", action="store_true",
                        help="ignora resultados anteriores")
    parser.add_argument("--importar", nargs="+",
                        help="lotes de probar_chat.py a importar (sin llamar a la API)")
    args = parser.parse_args()

    if args.importar:
        rutas = [r for patron in args.importar for r in glob.glob(patron)]
        filas = importar_lotes(rutas)
        import report
        report.generar_informe(filas)
        return

    modelos = (
        [m.strip() for m in args.modelos.split(",") if m.strip()]
        if args.modelos else None
    )
    ejecutar_benchmark(
        modelos=modelos,
        limite=args.limite,
        repeticiones=args.repeticiones,
        modo=args.modo,
        pausa=args.pausa,
        reanudar=not args.desde_cero,
        reintentos=args.reintentos,
    )


if __name__ == "__main__":
    main()
