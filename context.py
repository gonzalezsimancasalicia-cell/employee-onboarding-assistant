"""Carga y selección de contexto (dueño: A)."""

import json
import unicodedata

from config import DATA_DIR, MAX_DOCS, MAX_FAQ


# ---------- Carga de datos (igual que en el esqueleto) ----------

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


# ---------- Pieza 1: limpiar texto ----------

# Palabras que no ayudan a buscar (ya sin tildes)
PALABRAS_VACIAS = {
    "que", "como", "para", "por", "con", "una", "uno", "unos", "unas",
    "los", "las", "del", "mis", "mas", "hay", "puedo", "puede", "tengo",
    "tiene", "debo", "hoy", "desde", "otro", "otra", "cual", "donde",
    "cuando", "quien", "cuanto", "cuantos", "cuantas",
}

# Puentes entre cómo pregunta la gente y cómo están etiquetados los docs
SINONIMOS = {
    "pais": ["remoto", "ubicacion"],
    "extranjero": ["remoto", "ubicacion"],
    "fuera": ["remoto", "ubicacion"],
    "teletrabajo": ["remoto"],
    "ordenador": ["hardware", "portatil"],
    "enfermo": ["baja", "medica"],
    "libres": ["vacaciones"],
}


def _palabras(texto: str) -> list[str]:
    """Texto en minúsculas, sin tildes y separado en palabras."""
    texto = unicodedata.normalize("NFD", texto.lower())
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    texto = "".join(c if c.isalnum() else " " for c in texto)
    return texto.split()


def _raices(texto: str, con_sinonimos: bool = False) -> set[str]:
    """Primeras 5 letras de cada palabra útil (canal y canales coinciden)."""
    palabras = _palabras(texto)
    if con_sinonimos:
        for palabra in list(palabras):
            palabras += SINONIMOS.get(palabra, [])
    return {p[:5] for p in palabras if len(p) >= 3 and p not in PALABRAS_VACIAS}


# ---------- Pieza 2: puntuar documentos ----------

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

    # Día de onboarding (primera versión, se afina el día 4)
    if dia == 1 and "primer_dia" in tags:
        puntos += 1
    if dia >= 3 and "primer_dia" in tags:
        puntos -= 2
    if dia >= 3 and tags & {"onboarding", "primeras_semanas"}:
        puntos += 1

    return max(puntos, 1)


# ---------- Pieza 3: puntuar FAQ ----------

def _puntuar_faq(faq: dict, raices_consulta: set[str], ids_docs: set[str]) -> int:
    raices_tags = _raices(" ".join(faq.get("tags", [])))
    raices_pregunta = _raices(faq.get("pregunta", ""))

    puntos = 3 * len(raices_consulta & raices_tags) + 2 * len(raices_consulta & raices_pregunta)
    if puntos == 0:
        return 0
    if faq.get("doc_id") in ids_docs:
        puntos += 2
    return puntos


# ---------- Pieza 4: elegir los mejores ----------

def seleccionar_contexto(consulta: str, empleado: dict, dia: int) -> tuple[list[dict], list[dict]]:
    """Devuelve (docs, faq) relevantes: máximo MAX_DOCS docs y MAX_FAQ FAQ."""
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
