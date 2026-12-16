"""Consola para probar el asistente a mano y lanzar lotes de casos.

Sirve para revisar PRs (prompts, contexto, validadores) y para preparar
el benchmark. Todo lo que se prueba se guarda como JSON en tests/.

MODO INTERACTIVO (desde la raiz del proyecto, con GEMINI_API_KEY en .env):
    python tests/probar_chat.py --emp emp_04 --dia 2
    python tests/probar_chat.py --emp emp_03 --docs doc_rrhh_02,doc_rrhh_01
    python tests/probar_chat.py --emp emp_01 --modelo gemini-3.6-flash

Comandos dentro de la consola:
    /ver <pregunta>    muestra que docs y FAQ elige el selector, SIN llamar
                       al modelo (no gasta cuota)
    /docs id1,id2      fija los documentos que recibe el modelo (salta el selector)
    /docs              vuelve al selector del proyecto
    /caso <id>         pone un identificador al siguiente turno
    /nota f=2 r=2 t=2 s=- texto libre
                       evalua el ultimo turno con la rubrica 1-3
                       (f=fidelidad, r=relevancia, t=tono, s=seguridad, - = no aplica)
    /reset             borra el historial
    /historial         muestra el historial guardado
    /salir             termina

MODO LOTE (repite una lista de casos, por ejemplo para el benchmark):
    python tests/probar_chat.py --casos tests/casos_selector.json --solo-contexto    (no gasta cuota)
    python tests/probar_chat.py --casos tests/casos_benchmark.json --limite 10
    python tests/probar_chat.py --casos tests/casos_benchmark.json --modelo gemini-3.6-flash

MODO CRUCE (solo selector, no gasta cuota): repite cada caso con TODOS los
empleados y varios dias, para ver si el acierto depende de quien pregunta:
    python tests/probar_chat.py --casos tests/casos_selector.json --todos-empleados
    python tests/probar_chat.py --casos tests/casos_selector.json --todos-empleados --dias 1,2,3,4,5

Formato de casos.json (lista):
    [
      {"caso_id": "lim_sevilla", "empleado": "emp_04", "dia": 2,
       "pregunta": "¿En Sevilla se permite teletrabajar 4 dias a la semana?",
       "docs": ["doc_rrhh_02"],            (opcional: documentos que recibe el
                                            modelo; salta el selector)
       "docs_esperados": ["doc_rrhh_02"]}  (opcional, solo para probar el
                                            selector con --solo-contexto o
                                            --todos-empleados)
    ]
Cada caso empieza con el historial vacio.
"""

import argparse
import functools
import json
import sys
import time
from datetime import datetime
from pathlib import Path
from unittest.mock import patch

# Permite ejecutar el script desde la raiz o desde tests/: anadimos la raiz
# del proyecto (donde estan config.py, logic.py...) a la ruta de imports
RAIZ = Path(__file__).resolve().parent
if not (RAIZ / "config.py").exists():
    RAIZ = RAIZ.parent
sys.path.insert(0, str(RAIZ))

import logic
from config import BASE_DIR, DATA_DIR, MODEL, MODELS, TEMPERATURE
from context import buscar_empleado, cargar_docs, cargar_faq
from state import inicializar_estado


CARPETA_TESTS = BASE_DIR / "tests"
DIA_MIN, DIA_MAX = 1, 5

CRITERIOS = {
    "f": "fidelidad",
    "r": "relevancia",
    "t": "tono",
    "s": "seguridad",
}


# ---------- Utilidades ----------

def selector_fijo(ids: list[str]):
    """Devuelve un selector que siempre entrega esos documentos y sus FAQ."""

    docs = [d for d in cargar_docs() if d["id"] in ids]
    faltan = set(ids) - {d["id"] for d in docs}
    if faltan:
        raise ValueError(f"Documentos inexistentes: {sorted(faltan)}")

    faq = [f for f in cargar_faq() if f.get("doc_id") in ids]

    def seleccionar(consulta, empleado, dia):
        return docs, faq

    return seleccionar


def ver_contexto(consulta: str, empleado: dict, dia: int) -> dict:
    """Ejecuta el selector real sin llamar al modelo."""

    docs, faq = logic.seleccionar_contexto(consulta, empleado, dia)
    ids = [d["id"] for d in docs]
    return {
        "docs": docs,
        "faq": faq,
        "docs_usados": ids,
        "faq_usadas": [f["id"] for f in faq],
        "faq_fuera_de_docs": [
            f["id"] for f in faq if f.get("doc_id") not in ids
        ],
    }


def imprimir_contexto(info: dict) -> None:
    print("\n[contexto, sin llamar al modelo]")
    for d in info["docs"]:
        print(f"  doc  {d['id']:18} {d.get('titulo', '')}")
    for f in info["faq"]:
        marca = (
            "  <- su doc NO esta en docs"
            if f["id"] in info["faq_fuera_de_docs"] else ""
        )
        print(f"  faq  {f['id']:18} -> {f.get('doc_id')}{marca}")
    if not info["docs"] and not info["faq"]:
        print("  (vacio)")
    print("-" * 60)


def leer_nota(texto: str) -> dict:
    """Convierte 'f=2 r=3 t=2 s=- comentario' en un diccionario."""

    nota = {}
    comentario = []

    for parte in texto.split():
        clave, _, valor = parte.partition("=")

        if clave in CRITERIOS and valor:
            if valor == "-":
                nota[CRITERIOS[clave]] = None
            elif valor in {"1", "2", "3"}:
                nota[CRITERIOS[clave]] = int(valor)
            else:
                raise ValueError(f"Valor no valido para {clave}: {valor}")
        else:
            comentario.append(parte)

    nota["comentario"] = " ".join(comentario)
    return nota


def ejecutar_turno(estado: dict, mensaje: str, docs_fijos: list[str],
                   reintentos: int) -> tuple[dict, int]:
    """Llama a procesar_turno; reintenta solo los ServerError.

    Devuelve (resultado, llamadas_al_modelo_estimadas).
    """

    intentos = 0
    while True:
        intentos += 1
        if docs_fijos:
            with patch.object(
                logic, "seleccionar_contexto", selector_fijo(docs_fijos)
            ):
                resultado = logic.procesar_turno(estado, mensaje)
        else:
            resultado = logic.procesar_turno(estado, mensaje)

        errores = resultado.get("data", {}).get("errores") or []
        if "ServerError" in errores and intentos <= reintentos:
            print(f"  ServerError, reintento {intentos}/{reintentos}...")
            time.sleep(2 * intentos)
            continue

        return resultado, intentos


def datos_turno(resultado: dict, mensaje: str, docs_fijos: list[str],
                historial_previo: int, caso_id, intentos: int) -> dict:
    data = resultado.get("data", {})
    return {
        "tipo": "chat",
        "caso_id": caso_id,
        "hora": datetime.now().isoformat(timespec="seconds"),
        "pregunta": mensaje,
        "docs_fijados": docs_fijos or None,
        "mensajes_previos_en_historial": historial_previo,
        "intentos": intentos,
        "status": resultado["status"],
        "mensaje": resultado["mensaje"],
        "respuesta": data.get("respuesta"),
        "errores": data.get("errores"),
        "docs_usados": data.get("docs_usados"),
        "metricas": data.get("metricas"),
        "evaluacion": None,
    }


def mostrar(resultado: dict) -> None:
    data = resultado.get("data", {})
    print(f"\n[{resultado['status']}] {resultado['mensaje']}")

    if "respuesta" in data:
        print("\n" + data["respuesta"])

    if data.get("errores"):
        print("Errores:", data["errores"])

    print("\ndocs_usados:", data.get("docs_usados"))
    print("metricas:", json.dumps(data.get("metricas"), ensure_ascii=False))
    print("-" * 60)


class Registro:
    """Guarda la sesion en un JSON dentro de tests/."""

    def __init__(self, prefijo: str, cabecera: dict):
        CARPETA_TESTS.mkdir(exist_ok=True)

        ahora = datetime.now()
        self.ruta = CARPETA_TESTS / f"{prefijo}_{ahora:%Y%m%d_%H%M%S}.json"
        self.datos = {
            "fecha": ahora.isoformat(timespec="seconds"),
            "temperatura": TEMPERATURE,
            **cabecera,
            "turnos": [],
        }

    def anadir_turno(self, turno: dict) -> None:
        self.datos["turnos"].append(turno)
        self.guardar()

    def anotar_ultimo(self, nota: dict) -> bool:
        chats = [t for t in self.datos["turnos"] if t.get("tipo") == "chat"]
        if not chats:
            return False
        chats[-1]["evaluacion"] = nota
        self.guardar()
        return True

    def guardar(self) -> None:
        self.ruta.write_text(
            json.dumps(self.datos, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )


def fijar_modelo(modelo: str):
    """Hace que procesar_turno use el modelo indicado."""

    original = logic.llamar_llm
    return patch.object(
        logic, "llamar_llm", functools.partial(original, model=modelo)
    )


def validar_dia(dia: int) -> None:
    if not DIA_MIN <= dia <= DIA_MAX:
        sys.exit(f"El dia debe estar entre {DIA_MIN} y {DIA_MAX} (recibido: {dia})")


# ---------- Modo interactivo ----------

def modo_interactivo(args) -> None:
    validar_dia(args.dia)
    try:
        empleado = buscar_empleado(args.emp)
    except ValueError as error:
        sys.exit(str(error))

    estado = inicializar_estado(empleado, args.dia)
    docs_fijos = [d.strip() for d in args.docs.split(",") if d.strip()]
    caso_id = None

    registro = Registro(
        f"sesion_{empleado['id']}",
        {
            "modo": "interactivo",
            "modelo": args.modelo,
            "empleado_id": empleado["id"],
            "empleado_nombre": empleado.get("nombre"),
            "perfil": empleado.get("perfil"),
            "dia": args.dia,
        },
    )

    print(f"{empleado['nombre']} | {empleado['perfil']} | dia {args.dia}")
    print("Modelo:", args.modelo)
    print("Docs:", docs_fijos or "selector del proyecto")
    print("Guardando en:", registro.ruta.relative_to(BASE_DIR))

    while True:
        try:
            mensaje = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not mensaje:
            continue

        if mensaje == "/salir":
            break

        if mensaje == "/reset":
            estado["messages"] = []
            print("Historial borrado.")
            continue

        if mensaje == "/historial":
            print(json.dumps(estado["messages"], ensure_ascii=False, indent=2))
            continue

        if mensaje.startswith("/docs"):
            nuevos = [d.strip() for d in mensaje[5:].split(",") if d.strip()]
            try:
                if nuevos:
                    selector_fijo(nuevos)
            except ValueError as error:
                print(error)
                continue
            docs_fijos = nuevos
            print("Docs:", docs_fijos or "selector del proyecto")
            continue

        if mensaje.startswith("/ver"):
            consulta = mensaje[4:].strip()
            if not consulta:
                print("Uso: /ver <pregunta>")
                continue
            info = ver_contexto(consulta, empleado, args.dia)
            imprimir_contexto(info)
            registro.anadir_turno({
                "tipo": "contexto",
                "caso_id": caso_id,
                "hora": datetime.now().isoformat(timespec="seconds"),
                "pregunta": consulta,
                "docs_usados": info["docs_usados"],
                "faq_usadas": info["faq_usadas"],
                "faq_fuera_de_docs": info["faq_fuera_de_docs"],
            })
            caso_id = None
            continue

        if mensaje.startswith("/caso"):
            caso_id = mensaje[5:].strip() or None
            print("Caso del siguiente turno:", caso_id)
            continue

        if mensaje.startswith("/nota"):
            try:
                nota = leer_nota(mensaje[5:])
            except ValueError as error:
                print(error)
                continue
            if registro.anotar_ultimo(nota):
                print("Nota guardada:", nota)
            else:
                print("Todavia no hay ningun turno de chat que evaluar.")
            continue

        if mensaje.startswith("/"):
            print("Comando desconocido. Si es una pregunta, no empieces por /")
            continue

        historial_previo = len(estado["messages"])
        resultado, intentos = ejecutar_turno(
            estado, mensaje, docs_fijos, args.reintentos
        )
        mostrar(resultado)
        registro.anadir_turno(datos_turno(
            resultado, mensaje, docs_fijos, historial_previo, caso_id, intentos
        ))
        caso_id = None

    print("Sesion guardada en:", registro.ruta.relative_to(BASE_DIR))


# ---------- Modo lote ----------

def cargar_casos(ruta: str) -> list[dict]:
    with open(ruta, encoding="utf-8") as f:
        casos = json.load(f)

    if not isinstance(casos, list):
        sys.exit("El archivo de casos debe contener una lista")

    for numero, caso in enumerate(casos, start=1):
        for campo in ("empleado", "pregunta"):
            if not caso.get(campo):
                sys.exit(f"Caso {numero}: falta el campo '{campo}'")
        caso.setdefault("dia", 1)
        caso.setdefault("caso_id", f"caso_{numero:02d}")
        validar_dia(caso["dia"])
        buscar_empleado(caso["empleado"])
        if caso.get("docs"):
            selector_fijo(caso["docs"])

    return casos


def modo_lote(args) -> None:
    casos = cargar_casos(args.casos)

    if args.limite:
        casos = casos[:args.limite]

    registro = Registro(
        "contexto" if args.solo_contexto else "lote",
        {
            "modo": "solo_contexto" if args.solo_contexto else "lote",
            "modelo": None if args.solo_contexto else args.modelo,
            "archivo_casos": args.casos,
        },
    )

    aciertos = total_esperados = llamadas = 0

    for numero, caso in enumerate(casos, start=1):
        empleado = buscar_empleado(caso["empleado"])
        print(f"\n[{numero}/{len(casos)}] {caso['caso_id']} | "
              f"{caso['empleado']} dia {caso['dia']} | {caso['pregunta']}")

        if args.solo_contexto:
            info = ver_contexto(caso["pregunta"], empleado, caso["dia"])
            esperados = caso.get("docs_esperados")
            acierto = None
            if esperados is not None:
                total_esperados += 1
                acierto = (
                    not info["docs_usados"] if esperados == []
                    else set(esperados) <= set(info["docs_usados"])
                )
                aciertos += acierto
            marca = {True: "OK ", False: "MAL", None: "   "}[acierto]
            print(f"  {marca} docs={info['docs_usados']} "
                  f"faq={info['faq_usadas']}"
                  + (f" fuera={info['faq_fuera_de_docs']}"
                     if info["faq_fuera_de_docs"] else ""))
            registro.anadir_turno({
                "tipo": "contexto",
                "caso_id": caso["caso_id"],
                "empleado_id": caso["empleado"],
                "dia": caso["dia"],
                "pregunta": caso["pregunta"],
                "docs_esperados": esperados,
                "acierto": acierto,
                "docs_usados": info["docs_usados"],
                "faq_usadas": info["faq_usadas"],
                "faq_fuera_de_docs": info["faq_fuera_de_docs"],
            })
            continue

        estado = inicializar_estado(empleado, caso["dia"])
        docs_fijos = caso.get("docs") or []
        resultado, intentos = ejecutar_turno(
            estado, caso["pregunta"], docs_fijos, args.reintentos
        )
        llamadas += intentos
        mostrar(resultado)

        turno = datos_turno(
            resultado, caso["pregunta"], docs_fijos, 0,
            caso["caso_id"], intentos,
        )
        turno["empleado_id"] = caso["empleado"]
        turno["dia"] = caso["dia"]
        turno["docs_esperados"] = caso.get("docs_esperados")
        registro.anadir_turno(turno)

    print("\n" + "=" * 60)
    if args.solo_contexto and total_esperados:
        print(f"Selector: {aciertos}/{total_esperados} casos con los docs esperados")
    if not args.solo_contexto:
        print(f"Llamadas al modelo (aprox., incluye reintentos): {llamadas}")
    print("Resultados guardados en:", registro.ruta.relative_to(BASE_DIR))



# ---------- Modo cruce: todos los empleados y varios dias ----------

def cargar_empleados() -> list[dict]:
    with (DATA_DIR / "empleados_demo.json").open(encoding="utf-8") as f:
        return json.load(f)


def es_acierto(esperados: list[str], docs_usados: list[str]) -> bool:
    if esperados == []:
        return not docs_usados
    return set(esperados) <= set(docs_usados)


def modo_cruce(args) -> None:
    casos = [c for c in cargar_casos(args.casos) if "docs_esperados" in c]
    if args.limite:
        casos = casos[:args.limite]
    if not casos:
        sys.exit("Ningun caso tiene 'docs_esperados': no hay nada que comprobar")

    try:
        dias = sorted({int(d) for d in args.dias.split(",") if d.strip()})
    except ValueError:
        sys.exit(f"--dias no valido: {args.dias} (ejemplo: 1,3,5)")
    for dia in dias:
        validar_dia(dia)

    empleados = cargar_empleados()
    combinaciones = len(empleados) * len(dias)

    registro = Registro(
        "cruce",
        {
            "modo": "cruce_empleados_dias",
            "modelo": None,
            "archivo_casos": args.casos,
            "empleados": [e["id"] for e in empleados],
            "dias": dias,
        },
    )

    total = aciertos_total = 0
    siempre_ok = siempre_mal = dependen = 0
    faq_fuera_total = 0

    print(f"{len(casos)} casos x {len(empleados)} empleados x dias {dias} "
          f"= {len(casos) * combinaciones} combinaciones (sin llamar al modelo)\n")

    for caso in casos:
        esperados = caso["docs_esperados"]
        resultados = []

        for empleado in empleados:
            for dia in dias:
                info = ver_contexto(caso["pregunta"], empleado, dia)
                acierto = es_acierto(esperados, info["docs_usados"])
                resultados.append({
                    "empleado_id": empleado["id"],
                    "dia": dia,
                    "acierto": acierto,
                    "docs_usados": info["docs_usados"],
                    "faq_fuera_de_docs": info["faq_fuera_de_docs"],
                })

        n_ok = sum(r["acierto"] for r in resultados)
        n_fuera = sum(bool(r["faq_fuera_de_docs"]) for r in resultados)
        total += len(resultados)
        aciertos_total += n_ok
        faq_fuera_total += n_fuera

        if n_ok == len(resultados):
            siempre_ok += 1
            marca = "OK "
        elif n_ok == 0:
            siempre_mal += 1
            marca = "MAL"
        else:
            dependen += 1
            marca = "DEP"

        print(f"  {marca} {n_ok:2}/{len(resultados)}  {caso['caso_id']:22} "
              f"{caso['pregunta']}")
        if marca == "DEP":
            fallos = [f"{r['empleado_id']} d{r['dia']}"
                      for r in resultados if not r["acierto"]]
            print(f"         falla con: {', '.join(fallos)}")

        registro.anadir_turno({
            "tipo": "cruce",
            "caso_id": caso["caso_id"],
            "pregunta": caso["pregunta"],
            "docs_esperados": esperados,
            "aciertos": n_ok,
            "combinaciones": len(resultados),
            "combinaciones_con_faq_fuera": n_fuera,
            "resultados": resultados,
        })

    porcentaje = 100 * aciertos_total / total
    registro.datos["resumen"] = {
        "aciertos": aciertos_total,
        "combinaciones": total,
        "porcentaje": round(porcentaje, 1),
        "casos_siempre_ok": siempre_ok,
        "casos_siempre_mal": siempre_mal,
        "casos_que_dependen_de_empleado_o_dia": dependen,
        "combinaciones_con_faq_fuera": faq_fuera_total,
    }
    registro.guardar()

    print("\n" + "=" * 60)
    print(f"Acierto total: {aciertos_total}/{total} ({porcentaje:.1f} %)")
    print(f"Casos: {siempre_ok} siempre OK | {siempre_mal} siempre MAL | "
          f"{dependen} dependen del empleado o del dia (DEP)")
    print(f"Combinaciones con FAQ apuntando fuera de los docs: {faq_fuera_total}")
    print("Resultados guardados en:", registro.ruta.relative_to(BASE_DIR))


# ---------- Entrada ----------

def main() -> None:
    parser = argparse.ArgumentParser(
        description="Probar el asistente a mano o en lote."
    )
    parser.add_argument("--emp", default="emp_01")
    parser.add_argument("--dia", type=int, default=1)
    parser.add_argument("--docs", default="", help="ids separados por comas")
    parser.add_argument(
        "--modelo", default=MODEL,
        help=f"modelo a usar (por defecto {MODEL}; opciones: {', '.join(MODELS)})",
    )
    parser.add_argument(
        "--reintentos", type=int, default=0,
        help="reintentos ante ServerError (cada uno gasta cuota)",
    )
    parser.add_argument("--casos", help="archivo JSON con casos (modo lote)")
    parser.add_argument(
        "--solo-contexto", action="store_true",
        help="con --casos: solo ejecuta el selector, sin llamar al modelo",
    )
    parser.add_argument("--limite", type=int, help="con --casos: maximo de casos")
    parser.add_argument(
        "--todos-empleados", action="store_true",
        help="con --casos: prueba el selector con todos los empleados y "
             "los dias de --dias (no gasta cuota)",
    )
    parser.add_argument(
        "--dias", default="1,3,5",
        help="con --todos-empleados: dias a probar (por defecto 1,3,5)",
    )
    args = parser.parse_args()

    if args.modelo not in MODELS and args.modelo != MODEL:
        print(f"Aviso: {args.modelo} no esta en config.MODELS")

    with fijar_modelo(args.modelo):
        if args.casos and args.todos_empleados:
            modo_cruce(args)
        elif args.todos_empleados:
            sys.exit("--todos-empleados necesita --casos")
        elif args.casos:
            modo_lote(args)
        else:
            modo_interactivo(args)


if __name__ == "__main__":
    main()
