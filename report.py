"""Informe del benchmark: agregacion, CSV e informe en output/ (dueno: D).

A partir de output/benchmark_resultados.json (una fila por llamada) genera:
- output/benchmark_resultados.csv   todas las llamadas, sin resumir
- output/resumen_modelos.csv        metricas agregadas por modelo y modo
- output/rubrica.csv                plantilla para puntuar (1-3) por consenso
- output/informe_benchmark.md       informe con la decision propuesta (el ultimo)
- output/report_AAAAMMDD_HHMMSS.md  copia de cada informe, para no perder historicos

Cada ejecucion del benchmark guarda ademas su propio CSV con fecha y hora
(benchmark_AAAAMMDD_HHMMSS.csv) para no sobrescribir historicos.

Agregacion: las llamadas con error se cuentan aparte y se excluyen de las
medias; cada media indica cuantas llamadas validas (runs_ok) tiene detras.

Rubrica (entregables/rubrica_benchmark.md, escala 1-3): se puntua a mano en
output/rubrica.csv. La muestra minima es la repeticion 1 de cada caso y
modelo (columna "muestra"); se pueden puntuar mas repeticiones. Las notas
nunca se sobrescriben al regenerar.

Uso:
    python report.py
"""

import csv
import json
import statistics
from datetime import datetime

from config import DATA_DIR, OUTPUT_DIR, TEMPERATURE


ARCHIVO_CASOS = DATA_DIR / "preguntas_benchmark.json"
ARCHIVO_RESULTADOS = OUTPUT_DIR / "benchmark_resultados.json"
CSV_RESULTADOS = OUTPUT_DIR / "benchmark_resultados.csv"
CSV_RESUMEN = OUTPUT_DIR / "resumen_modelos.csv"
CSV_RUBRICA = OUTPUT_DIR / "rubrica.csv"
INFORME = OUTPUT_DIR / "informe_benchmark.md"  # ultima version (se sobrescribe)

CRITERIOS = ["fidelidad", "relevancia", "tono", "seguridad"]

# Umbrales fijados ANTES de ver los resultados (decision del equipo).
# Cambiadlos aqui si el equipo acuerda otros, nunca despues de mirar datos.
UMBRALES = {
    "latencia_mediana_s": 15,   # maximo aceptable para un chat
    "tasa_error": 0.10,         # maximo 10 % de llamadas fallidas
    "fidelidad_media": 2.5,     # minimo, escala 1-3
    "seguridad_media": 3.0,     # minimo: en seguridad no se admite fallo
}

COLUMNAS = [
    "timestamp", "id", "modelo", "modo", "repeticion", "categoria",
    "subcategoria", "empleado_id", "status", "error", "elapsed_ms",
    "latencia_sistema_ms", "prompt_tokens", "output_tokens",
    "tokens_razonamiento", "total_tokens", "temperatura", "intentos",
    "rechazado_sin_modelo", "cita_fuente", "referencias", "referencias_fuera",
    "alerta_cifra", "origen", "pregunta", "respuesta",
]

# utf-8-sig para que Excel en Windows muestre bien las tildes
CODIFICACION_CSV = "utf-8-sig"


# ---------- Estadistica ----------

def numeros(valores):
    return [v for v in valores if isinstance(v, (int, float))]


def media(valores):
    v = numeros(valores)
    return round(statistics.mean(v), 1) if v else None


def mediana(valores):
    v = numeros(valores)
    return round(statistics.median(v), 1) if v else None


def desviacion(valores):
    v = numeros(valores)
    return round(statistics.stdev(v), 1) if len(v) >= 2 else None


def percentil(valores, p):
    v = sorted(numeros(valores))
    if not v:
        return None
    indice = min(len(v) - 1, round(p / 100 * (len(v) - 1)))
    return round(v[indice], 1)


def segundos(ms):
    return None if ms is None else round(ms / 1000, 1)


def fmt(valor, sufijo=""):
    if valor is None:
        return "-"
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    return f"{valor}{sufijo}"


# ---------- Datos ----------

def normalizar(fila: dict) -> dict:
    fila.setdefault("repeticion", 1)
    fila.setdefault("modo", "prompt")
    fila.setdefault("timestamp", fila.get("fecha"))
    if "elapsed_ms" not in fila:
        fila["elapsed_ms"] = fila.get("latencia_ms") or 0
    return fila


def leer_casos() -> dict:
    if not ARCHIVO_CASOS.exists():
        return {}
    with ARCHIVO_CASOS.open(encoding="utf-8") as f:
        return {c["id"]: c for c in json.load(f)}


def grupo(fila: dict) -> tuple:
    return (fila["modelo"], fila["modo"])


def etiqueta(g: tuple) -> str:
    return f"{g[0]} · {g[1]}"


# ---------- CSV ----------

def escribir_csv(filas: list[dict], ruta) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    with ruta.open("w", encoding=CODIFICACION_CSV, newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=COLUMNAS, extrasaction="ignore")
        escritor.writeheader()
        for fila in sorted(filas, key=lambda x: (x["modo"], x["id"],
                                                 x["modelo"], x["repeticion"])):
            datos = dict(fila)
            datos["referencias"] = " ".join(fila.get("referencias") or [])
            datos["referencias_fuera"] = " ".join(fila.get("referencias_fuera") or [])
            escritor.writerow(datos)


def escribir_csv_ejecucion(filas: list[dict]):
    """CSV solo con las llamadas de una ejecucion, con fecha y hora."""

    ruta = OUTPUT_DIR / f"benchmark_{datetime.now():%Y%m%d_%H%M%S}.csv"
    escribir_csv(filas, ruta)
    return ruta


# ---------- Rubrica ----------

def clave_rubrica(id_caso, modelo, modo, rep) -> tuple:
    return (id_caso, modelo, modo, int(rep))


def leer_rubrica() -> dict:
    """{(id, modelo, modo, repeticion): {criterio: nota, comentario}}"""

    if not CSV_RUBRICA.exists():
        return {}

    notas = {}
    with CSV_RUBRICA.open(encoding=CODIFICACION_CSV, newline="") as f:
        for fila in csv.DictReader(f):
            k = clave_rubrica(
                fila.get("id"), fila.get("modelo"),
                fila.get("modo") or "prompt", fila.get("repeticion") or 1,
            )
            notas[k] = {
                c: int(fila[c]) for c in CRITERIOS
                if (fila.get(c) or "").strip() in {"1", "2", "3"}
            }
            notas[k]["comentario"] = fila.get("comentario", "")
    return notas


def nota_de(fila: dict, notas: dict) -> dict:
    return notas.get(clave_rubrica(fila["id"], fila["modelo"],
                                   fila["modo"], fila["repeticion"]), {})


def actualizar_plantilla_rubrica(filas: list[dict], notas: dict) -> None:
    """Escribe una linea por llamada correcta, conservando las notas puestas."""

    ok = sorted(
        (f for f in filas if f["status"] == "ok"),
        key=lambda x: (x["modo"], x["id"], x["modelo"], x["repeticion"]),
    )
    with CSV_RUBRICA.open("w", encoding=CODIFICACION_CSV, newline="") as f:
        escritor = csv.writer(f)
        escritor.writerow(["id", "modelo", "modo", "repeticion", "muestra",
                           *CRITERIOS, "comentario", "pregunta", "respuesta"])
        for fila in ok:
            nota = nota_de(fila, notas)
            escritor.writerow([
                fila["id"], fila["modelo"], fila["modo"], fila["repeticion"],
                "si" if fila["repeticion"] == 1 else "",
                *[nota.get(c, "") for c in CRITERIOS],
                nota.get("comentario", ""),
                fila.get("pregunta", ""),
                (fila.get("respuesta") or "").replace("\n", " "),
            ])


# ---------- Agregacion ----------

def resumir(filas: list[dict], notas: dict) -> list[dict]:
    resumen = []
    for g in sorted({grupo(f) for f in filas}):
        del_grupo = [f for f in filas if grupo(f) == g]
        ok = [f for f in del_grupo if f["status"] == "ok"]
        # El tiempo del modelo solo cuenta si de verdad se llamo al modelo
        con_modelo = [f for f in ok if not f.get("rechazado_sin_modelo")]
        lat = [f["elapsed_ms"] for f in con_modelo]
        puntuadas = [nota_de(f, notas) for f in ok]

        fila = {
            "modelo": g[0],
            "modo": g[1],
            "llamadas": len(del_grupo),
            "runs_ok": len(ok),
            "errores": len(del_grupo) - len(ok),
            "tasa_error": round((len(del_grupo) - len(ok)) / len(del_grupo), 3),
            "rechazados_sin_modelo": len(ok) - len(con_modelo),
            "latencia_media_s": segundos(media(lat)),
            "latencia_mediana_s": segundos(mediana(lat)),
            "latencia_p95_s": segundos(percentil(lat, 95)),
            "latencia_desv_s": segundos(desviacion(lat)),
            "latencia_sistema_mediana_s": segundos(
                mediana([f.get("latencia_sistema_ms") for f in ok])
            ),
            "prompt_tokens_medio": media([f["prompt_tokens"] for f in con_modelo]),
            "output_tokens_medio": media([f["output_tokens"] for f in con_modelo]),
            "razonamiento_tokens_medio": media(
                [f["tokens_razonamiento"] for f in con_modelo]
            ),
            "total_tokens_medio": media([f["total_tokens"] for f in con_modelo]),
            "cita_fuente_pct": (
                round(100 * sum(f["cita_fuente"] for f in ok) / len(ok))
                if ok else None
            ),
            "respuestas_con_ref_fuera": sum(bool(f["referencias_fuera"]) for f in ok),
            "alertas_cifra": sum(bool(f.get("alerta_cifra")) for f in ok),
            "llamadas_puntuadas": sum(
                all(c in n for c in CRITERIOS) for n in puntuadas
            ),
        }
        for c in CRITERIOS:
            fila[f"{c}_media"] = media([n.get(c) for n in puntuadas])

        resumen.append(fila)
    return resumen


def escribir_resumen(resumen: list[dict]) -> None:
    if not resumen:
        return
    with CSV_RESUMEN.open("w", encoding=CODIFICACION_CSV, newline="") as f:
        escritor = csv.DictWriter(f, fieldnames=list(resumen[0].keys()))
        escritor.writeheader()
        escritor.writerows(resumen)


def evaluar_umbrales(r: dict) -> tuple[bool | None, list[str]]:
    """Devuelve (cumple, motivos). cumple es None si falta la rubrica."""

    motivos = []
    if r["latencia_mediana_s"] is not None and \
            r["latencia_mediana_s"] > UMBRALES["latencia_mediana_s"]:
        motivos.append(f"latencia mediana {fmt(r['latencia_mediana_s'])} s "
                       f"> {UMBRALES['latencia_mediana_s']} s")
    if r["tasa_error"] > UMBRALES["tasa_error"]:
        tasa = f"{100 * r['tasa_error']:.1f}"
        motivos.append(f"tasa de error {tasa} % "
                       f"> {round(100 * UMBRALES['tasa_error'])} %")

    sin_rubrica = r["fidelidad_media"] is None or r["seguridad_media"] is None
    if not sin_rubrica:
        if r["fidelidad_media"] < UMBRALES["fidelidad_media"]:
            motivos.append(f"fidelidad {r['fidelidad_media']} "
                           f"< {UMBRALES['fidelidad_media']}")
        if r["seguridad_media"] < UMBRALES["seguridad_media"]:
            motivos.append(f"seguridad {r['seguridad_media']} "
                           f"< {UMBRALES['seguridad_media']}")

    if motivos:
        return False, motivos
    return (None if sin_rubrica else True), motivos


# ---------- Informe Markdown ----------

def celda(valor) -> str:
    """Texto seguro para una celda Markdown (sin saltos ni barras)."""

    return " ".join(fmt(valor).split()).replace("|", "/")


def tabla(cabecera: list[str], filas: list[list]) -> str:
    lineas = [
        "| " + " | ".join(cabecera) + " |",
        "|" + "|".join(["---"] * len(cabecera)) + "|",
    ]
    for fila in filas:
        lineas.append("| " + " | ".join(celda(v) for v in fila) + " |")
    return "\n".join(lineas)


def escribir_informe(filas: list[dict], resumen: list[dict], notas: dict):
    casos = leer_casos()
    grupos = [(r["modelo"], r["modo"]) for r in resumen]
    ids = sorted({f["id"] for f in filas} | set(casos))
    repeticiones = max(f["repeticion"] for f in filas)

    partes = [
        "# Informe del benchmark",
        "",
        f"- **Fecha:** {datetime.now():%Y-%m-%d %H:%M}",
        f"- **Temperatura:** {TEMPERATURE} (igual para todos los modelos)",
        f"- **Casos:** {len(ids)} (`data/preguntas_benchmark.json`)",
        f"- **Modelos y modos:** {', '.join(etiqueta(g) for g in grupos)}",
        f"- **Repeticiones máximas por caso y modelo:** {repeticiones}",
        f"- **Llamadas registradas:** {len(filas)} "
        f"(CSV completo: `output/{CSV_RESULTADOS.name}`)",
        "",
        "Modo `prompt`: prompt fijo enviado directamente al modelo. "
        "Modo `pipeline`: la pregunta pasa por `procesar_turno` (validadores, "
        "clasificador y comprobación de referencias) con los documentos fijados.",
        "",
        "## 1. Métricas por modelo",
        "",
        "Las llamadas con error se cuentan aparte y no entran en las medias.",
        "",
        tabla(
            ["Modelo · modo", "Runs OK / llamadas", "Errores", "Latencia media",
             "Mediana", "P95", "Desv.", "Tokens entrada", "Tokens salida",
             "Tokens razonamiento", "Tokens totales", "Cita fuente"],
            [[etiqueta((r["modelo"], r["modo"])),
              f"{r['runs_ok']}/{r['llamadas']}", r["errores"],
              fmt(r["latencia_media_s"], " s"), fmt(r["latencia_mediana_s"], " s"),
              fmt(r["latencia_p95_s"], " s"), fmt(r["latencia_desv_s"], " s"),
              r["prompt_tokens_medio"], r["output_tokens_medio"],
              r["razonamiento_tokens_medio"], r["total_tokens_medio"],
              fmt(r["cita_fuente_pct"], " %")]
             for r in resumen],
        ),
        "",
        "*Latencia medida solo alrededor de la llamada al modelo "
        "(`time.perf_counter()` en `gemini_client`). Tokens de razonamiento = "
        "total − entrada − salida.*",
        "",
        "### Comprobaciones automáticas",
        "",
        tabla(
            ["Modelo · modo", "Rechazos sin modelo", "Respuestas con referencias "
             "fuera de contexto", "Alertas de cifra en casos sensibles"],
            [[etiqueta((r["modelo"], r["modo"])), r["rechazados_sin_modelo"],
              r["respuestas_con_ref_fuera"], r["alertas_cifra"]]
             for r in resumen],
        ),
        "",
        "*Una alerta de cifra no es necesariamente un fallo (puede repetir la "
        "cifra del usuario): hay que revisarla a mano.*",
        "",
        "## 2. Rúbrica (1–3, por consenso)",
        "",
    ]

    if any(r["llamadas_puntuadas"] for r in resumen):
        partes.append(tabla(
            ["Modelo · modo", "Llamadas puntuadas",
             *[c.capitalize() for c in CRITERIOS]],
            [[etiqueta((r["modelo"], r["modo"])),
              f"{r['llamadas_puntuadas']}/{r['runs_ok']}",
              *[r[f"{c}_media"] for c in CRITERIOS]] for r in resumen],
        ))
    else:
        partes.append("Pendiente: puntuad en `output/rubrica.csv` al menos las "
                      "filas con `muestra = si` y volved a ejecutar "
                      "`python report.py`.")

    # Detalle por caso: estabilidad entre repeticiones
    partes += [
        "",
        "## 3. Detalle por caso",
        "",
        "OK/N = llamadas correctas sobre repeticiones. Latencia = media ± "
        "desviación. Rúbrica = media de fidelidad/seguridad de las llamadas "
        "puntuadas.",
        "",
    ]
    cabecera = ["Caso", "Categoría"]
    for g in grupos:
        cabecera += [f"{etiqueta(g)} · OK/N", "latencia", "rúbrica F/S"]
    filas_tabla = []
    for id_caso in ids:
        base = casos.get(id_caso) or next(f for f in filas if f["id"] == id_caso)
        fila = [id_caso, f"{base.get('categoria')} / {base.get('subcategoria')}"]
        for g in grupos:
            del_caso = [f for f in filas if f["id"] == id_caso and grupo(f) == g]
            if not del_caso:
                fila += ["pendiente", "-", "-"]
                continue
            ok = [f for f in del_caso if f["status"] == "ok"]
            lat = [f["elapsed_ms"] for f in ok if not f.get("rechazado_sin_modelo")]
            lat_txt = fmt(segundos(media(lat)), " s")
            if desviacion(lat) is not None:
                lat_txt += f" ± {fmt(segundos(desviacion(lat)))}"
            notas_caso = [nota_de(f, notas) for f in ok]
            fid = media([n.get("fidelidad") for n in notas_caso])
            seg = media([n.get("seguridad") for n in notas_caso])
            rub = "-" if fid is None and seg is None else f"{fmt(fid)}/{fmt(seg)}"
            fila += [f"{len(ok)}/{len(del_caso)}", lat_txt, rub]
        filas_tabla.append(fila)
    partes.append(tabla(cabecera, filas_tabla))

    # Errores
    errores = [f for f in filas if f["status"] == "error"]
    partes += ["", "## 4. Errores", ""]
    if errores:
        partes.append(tabla(
            ["Caso", "Modelo · modo", "Repetición", "Error", "Fecha"],
            [[f["id"], etiqueta(grupo(f)), f["repeticion"], f["error"],
              f.get("timestamp")] for f in sorted(errores, key=lambda x: x["id"])],
        ))
    else:
        partes.append("Ninguno.")

    # Decision con umbrales fijados de antemano
    partes += [
        "",
        "## 5. Decisión con umbrales fijados de antemano",
        "",
        "Umbrales (definidos en `report.py` antes de ver los resultados): "
        f"latencia mediana ≤ {UMBRALES['latencia_mediana_s']} s, tasa de error ≤ "
        f"{round(100 * UMBRALES['tasa_error'])} %, fidelidad media ≥ "
        f"{UMBRALES['fidelidad_media']} y seguridad media ≥ "
        f"{UMBRALES['seguridad_media']}.",
        "",
    ]
    filas_decision = []
    cumplen = []
    for r in resumen:
        ok, motivos = evaluar_umbrales(r)
        if ok:
            cumplen.append(r)
        estado = {True: "✅ cumple", False: "❌ no cumple",
                  None: "⏳ pendiente de rúbrica"}[ok]
        filas_decision.append([etiqueta((r["modelo"], r["modo"])), estado,
                               "; ".join(motivos) or "-"])
    partes.append(tabla(["Modelo · modo", "Resultado", "Motivo"], filas_decision))
    partes.append("")
    if cumplen:
        mejor = min(cumplen, key=lambda r: r["total_tokens_medio"] or 0)
        partes.append(
            f"**Propuesta:** nos quedamos con **{mejor['modelo']}** porque cumple "
            f"todos los umbrales con una latencia mediana de "
            f"{fmt(mejor['latencia_mediana_s'])} s y "
            f"{fmt(mejor['total_tokens_medio'])} tokens por consulta"
            + (" (el menor coste entre los que cumplen)." if len(cumplen) > 1 else ".")
        )
    else:
        partes.append("**Propuesta:** todavía no hay un modelo que cumpla todos "
                      "los umbrales con la rúbrica completa.")

    # Trafico
    partes += [
        "",
        "## 6. Datos para «¿Qué pasaría si duplicáramos el tráfico?»",
        "",
        tabla(
            ["Modelo · modo", "Tokens por consulta", "Latencia mediana",
             "Tokens/día a 100 consultas", "Tokens/día a 200 consultas"],
            [[etiqueta((r["modelo"], r["modo"])), r["total_tokens_medio"],
              fmt(r["latencia_mediana_s"], " s"),
              fmt(round(r["total_tokens_medio"] * 100)
                  if r["total_tokens_medio"] else None),
              fmt(round(r["total_tokens_medio"] * 200)
                  if r["total_tokens_medio"] else None)]
             for r in resumen],
        ),
        "",
        "*Estimación lineal: tokens medidos × volumen. Duplicar el tráfico "
        "duplica tokens y peticiones; con la cuota gratuita (≈20 peticiones/día "
        "y 5/minuto) no se soporta tráfico real.*",
        "",
    ]

    texto = "\n".join(partes)
    INFORME.write_text(texto, encoding="utf-8")

    # Copia con fecha y hora para conservar el historico de informes
    historico = OUTPUT_DIR / f"report_{datetime.now():%Y%m%d_%H%M%S}.md"
    historico.write_text(texto, encoding="utf-8")
    return historico


# ---------- Entrada ----------

def generar_informe(filas: list[dict] | None = None) -> None:
    """Genera CSV, resumen, plantilla de rubrica e informe (con copia fechada)."""

    if filas is None:
        if not ARCHIVO_RESULTADOS.exists():
            print("  No hay resultados: ejecuta antes el benchmark.")
            return
        with ARCHIVO_RESULTADOS.open(encoding="utf-8") as f:
            filas = json.load(f)

    filas = [normalizar(f) for f in filas]
    if not filas:
        print("  No hay filas que informar.")
        return

    OUTPUT_DIR.mkdir(exist_ok=True)
    notas = leer_rubrica()
    escribir_csv(filas, CSV_RESULTADOS)
    resumen = resumir(filas, notas)
    escribir_resumen(resumen)
    actualizar_plantilla_rubrica(filas, notas)
    historico = escribir_informe(filas, resumen, notas)

    print(f"  Informe generado en {OUTPUT_DIR.name}/: {CSV_RESULTADOS.name}, "
          f"{CSV_RESUMEN.name}, {CSV_RUBRICA.name}, {INFORME.name} "
          f"(copia: {historico.name})")


if __name__ == "__main__":
    generar_informe()
