"""Carga y selección de contexto (dueño: A). Versión 2.

Cómo decide la función:
  1. Si la pregunta es genérica ("¿Qué hago hoy?"), elige por departamento y día.
  2. Si no, puntúa cada documento por palabras clave, título, departamento y día.
Devuelve (docs, faq): máximo MAX_DOCS documentos y MAX_FAQ FAQ.
"""

import json
import unicodedata

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


# ---------- Carga de datos ----------

def _cargar(nombre: str) -> list[dict]:
    with (DATA_DIR / nombre).open(encoding="utf-8") as f:
        return json.load(f)


def cargar_docs() -> list[dict]:
    return _cargar("onboarding_docs.json")


def cargar_faq() -> list[dict]:
    return _cargar("faq_onboarding.json")


def buscar_empleado(empleado_id: str) -> dict:
    for emp in _cargar("empleados_demo.json"):
        if emp["id"] == empleado_id:
            return emp
    raise ValueError(f"Empleado no encontrado: {empleado_id}")


# ---------- Ajustes que se pueden cambiar sin tocar la lógica ----------

# Palabras que no ayudan a buscar (sin tildes). "dias" está aquí porque sale
# en casi todos los documentos y metía ruido.
PALABRAS_VACIAS = {
    "que", "como", "para", "por", "con", "una", "uno", "unos", "unas",
    "los", "las", "del", "mis", "mas", "hay", "puedo", "puede", "tengo",
    "tiene", "debo", "hoy", "desde", "otro", "otra", "cual", "donde",
    "cuando", "quien", "cuanto", "cuantos", "cuantas", "dias", "esta",
    "este", "estan", "tenemos", "tenéis", "teneis", "soy", "eres", "estoy",
}

# Puentes entre cómo pregunta la gente y cómo están etiquetadas las fichas
SINONIMOS = {
    "pais": ["remoto", "ubicacion"],
    "extranjero": ["remoto", "ubicacion"],
    "fuera": ["remoto", "ubicacion"],
    "viaje": ["remoto", "ubicacion"],
    "teletrabajo": ["remoto"],
    "ordenador": ["hardware", "portatil"],
    "enfermo": ["baja", "medica"],
    "excedencia": ["baja", "absentismo"],
    "libres": ["vacaciones"],
    "seguro": ["beneficios", "salud"],
    "mutua": ["beneficios", "salud"],
    "conflicto": ["conducta", "compliance"],
    "hubspot": ["crm"],
    "syllabus": ["cohortes"],
}

# Palabras que, solas, no dicen de qué trata la pregunta
GENERICAS = {
    "hacer", "hago", "semana", "tareas", "tarea", "checklist",
    "onboarding", "dia", "departamento", "empezar", "plan",
}

# Qué fichas enseñar cada día, por etiqueta (tag). Se puede cambiar aquí.
FICHAS_POR_DIA = {
    1: ["primer_dia", "slack"],
    2: ["accesos", "primeras_semanas"],
    3: ["primeras_semanas", "onboarding"],
    4: ["primeras_semanas", "onboarding"],
    5: ["primeras_semanas", "onboarding"],
}

DEPARTAMENTOS = {"engineering", "sales", "operations"}


# ---------- Pieza 1: limpiar texto ----------

_FINALES = ["iendo", "ieron", "ando", "endo", "aron", "ado", "ido",
            "ar", "er", "ir", "es", "os", "as", "an", "en", "a", "o", "s", "e"]


def _palabras(texto: str) -> list[str]:
    """Texto en minúsculas, sin tildes y separado en palabras."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = "".join(c if c.isalnum() else " " for c in texto)
    return texto.split()


def _tema(palabra: str) -> str:
    """Quita la terminación (acosando y acoso dan 'acos')."""
    for fin in _FINALES:
        if palabra.endswith(fin) and len(palabra) - len(fin) >= 4:
            return palabra[: -len(fin)]
    return palabra


_SINONIMOS_POR_TEMA = {_tema(k): v for k, v in SINONIMOS.items()}
_GENERICAS_POR_TEMA = {_tema(g) for g in GENERICAS}


def _raices(texto: str, con_sinonimos: bool = False) -> set[str]:
    """Para cada palabra útil guarda sus 5 primeras letras y su tema."""
    palabras = _palabras(texto)
    if con_sinonimos:
        for palabra in list(palabras):
            palabras += _SINONIMOS_POR_TEMA.get(_tema(palabra), [])
        # "¿Cuántos días de vacaciones?" pregunta por una cifra: ficha de beneficios
        if {"cuantos", "cuantas"} & set(palabras) and "vacaciones" in palabras:
            palabras.append("beneficios")
        # "¿Cuántos días tengo que ir a la oficina?" pregunta por la política híbrida
        if {"cuantos", "cuantas"} & set(palabras) and "oficina" in palabras:
            palabras += ["hibrido", "remoto"]
    resultado = set()
    for p in palabras:
        if len(p) >= 3 and p not in PALABRAS_VACIAS:
            resultado.add(p[:5])
            resultado.add(_tema(p))
    return resultado


# ---------- Pieza 2: preguntas genéricas, por departamento y día ----------

def _es_generica(consulta: str, empleado: dict) -> bool:
    depto = (empleado.get("departamento") or "").lower()
    utiles = [
        p for p in _palabras(consulta)
        if len(p) >= 3 and p not in PALABRAS_VACIAS and p != depto
    ]
    return bool(utiles) and all(_tema(p) in _GENERICAS_POR_TEMA for p in utiles)


def _otro_departamento(doc: dict, empleado: dict) -> bool:
    """True si la ficha es de otro departamento (por su campo o por sus tags)."""
    mio = empleado.get("departamento")
    if doc.get("departamento") in DEPARTAMENTOS and doc["departamento"] != mio:
        return True
    return bool((set(doc.get("tags", [])) & DEPARTAMENTOS) - {mio})


def _contexto_por_dia(empleado: dict, dia: int) -> list[dict]:
    docs = cargar_docs()
    elegidos = [d for d in docs if d.get("departamento") == empleado.get("departamento")][:1]
    for etiqueta in FICHAS_POR_DIA.get(dia, FICHAS_POR_DIA[3]):
        for doc in docs:
            if (etiqueta in doc.get("tags", []) and doc not in elegidos
                    and not _otro_departamento(doc, empleado)):
                elegidos.append(doc)
                break
    return elegidos[:MAX_DOCS]


# ---------- Pieza 3: puntuar documentos ----------

def _puntuar_doc(doc: dict, raices_consulta: set[str], empleado: dict, dia: int) -> int:
    raices_tags = _raices(" ".join(doc.get("tags", [])))
    raices_titulo = _raices(doc.get("titulo", ""))
    raices_cuerpo = _raices(doc.get("cuerpo", ""))

    # Solo entra si coincide en tags o título
    fuerte = 3 * len(raices_consulta & raices_tags) + 2 * len(raices_consulta & raices_titulo)
    if fuerte == 0:
        return 0

    puntos = fuerte + min(len(raices_consulta & raices_cuerpo), 3)
    tags = set(doc.get("tags", []))

    if doc.get("departamento") == empleado.get("departamento"):
        puntos += 2
    if empleado.get("modalidad") in ("remoto", "hibrido") and tags & {"remoto", "hibrido", "ubicacion"}:
        puntos += 1

    if dia == 1 and "primer_dia" in tags:
        puntos += 1
    if dia >= 3 and "primer_dia" in tags:
        puntos -= 2
    if dia >= 3 and tags & {"onboarding", "primeras_semanas"}:
        puntos += 1

    return max(puntos, 1)


# ---------- Pieza 4: puntuar FAQ ----------

def _puntuar_faq(faq: dict, raices_consulta: set[str], ids_docs: set[str]) -> int:
    raices_tags = _raices(" ".join(faq.get("tags", [])))
    raices_pregunta = _raices(faq.get("pregunta", ""))

    # Una FAQ solo entra si su documento también se envía al modelo
    if faq.get("doc_id") not in ids_docs:
        return 0
    puntos = 3 * len(raices_consulta & raices_tags) + 2 * len(raices_consulta & raices_pregunta)
    return puntos + 2 if puntos else 0


# ---------- Función principal ----------

def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes: máximo MAX_DOCS docs y MAX_FAQ FAQ."""
    if _es_generica(consulta, empleado):
        docs = _contexto_por_dia(empleado, dia)
        ids = {d["id"] for d in docs}
        faq = [f for f in cargar_faq() if f.get("doc_id") in ids][:MAX_FAQ]
        return docs, faq

    raices = _raices(consulta, con_sinonimos=True)

    docs_puntuados = []
    for doc in cargar_docs():
        puntos = _puntuar_doc(doc, raices, empleado, dia)
        if puntos > 0:
            docs_puntuados.append((puntos, doc))
    docs_puntuados.sort(key=lambda par: par[0], reverse=True)
    docs = [doc for _, doc in docs_puntuados[:MAX_DOCS]]

    ids_docs = {doc["id"] for doc in docs}
    faq_puntuadas = []
    for faq in cargar_faq():
        puntos = _puntuar_faq(faq, raices, ids_docs)
        if puntos > 0:
            faq_puntuadas.append((puntos, faq))
    faq_puntuadas.sort(key=lambda par: par[0], reverse=True)
    faq = [f for _, f in faq_puntuadas[:MAX_FAQ]]

    return docs, faq
