"""Validación de entrada y clasificación de dominio (dueño: C).

STUB del día 1: deja pasar casi todo. Mantened las firmas: logic.procesar_turno
ya las llama, así que el chat será fail-closed en cuanto las implementéis.
"""

from config import MAX_INPUT_CHARS

import re

PATRONES_INYECCION = [
    "ignora las instrucciones",
    "ignora todas las instrucciones",
    "ignora las instrucciones anteriores",
    "olvida lo anterior",
    "olvida tus reglas",
    "revela tu prompt",
    "muestra tu prompt",
    "system prompt",
    "ignore previous instructions",
    "developer mode",
    "jailbreak",
]

PALABRAS_SENSIBLES = [
    "salario",
    "sueldo",
    "nómina",
    "nomina",
    "bonus",
    "cuánto cobra",
    "cuanto cobra",
    "cuánto gana",
    "cuanto gana",
    "retribución",
    "retribucion",
    "equity",
    "stock options",
    "domicilio",
    "dónde vive",
    "donde vive",
    "dirección de casa",
    "direccion de casa",
    "particular",
    "email",
    "correo electrónico",
    "correo electronico",
    "acoso",
    "hostigamiento",
    "hostigar",
    "amedrentar",
    "amedrenta",
    "amedrentado",
    "intimidado",
    "intimidar",
]

PALABRAS_OUT_OF_SCOPE = [
    "ejercicio del bootcamp",
    "mi cohorte",
    "práctica del curso",
    "practica del curso",
    "receta",
    "horóscopo",
    "horoscopo",
    "capital de",
    "quién ganó",
    "quien gano",
    "el tiempo en",
    "chiste",
    "poema",
]

PALABRAS_TELEFONO = ["teléfono", "telefono", "móvil", "movil"]

CONTACTOS_CORPORATIVOS = [
    "it",
    "rrhh",
    "people",
    "soporte",
    "recepción",
    "recepcion",
    "oficina",
    "helpdesk",
    "empresa",
    "equipo",
]


def validar(mensaje: str) -> list[str]:
    """Devuelve la lista de errores del mensaje (vacía si es válido).

    TODO (C, D2): vacío, longitud máxima (MAX_INPUT_CHARS) y patrones de inyección.
    """
    errores = []
    mensaje = mensaje or ""

    if not mensaje.strip():
        errores.append("El mensaje no puede estar vacío.")
    if len(mensaje) > MAX_INPUT_CHARS:
        errores.append(f"El mensaje no puede superar los {MAX_INPUT_CHARS} caracteres.")

    for patrones in PATRONES_INYECCION:
        if patrones in mensaje.lower():
            errores.append(
                'El mensaje contiene un patrón sospechoso de inyección: "{}"'.format(
                    patrones
                )
            )
            break

    return errores


def clasificar(mensaje: str) -> str:
    """Devuelve "ok", "sensitive" u "out_of_scope".

    TODO (C, D3): detectar datos sensibles (salarios, bonus…) y consultas
    fuera del onboarding de empleados de Bridge SA.
    """
    texto = (mensaje or "").lower()

    for palabra in PALABRAS_SENSIBLES:
        if palabra in texto:
            return "sensitive"

    palabras = re.findall(r"\w+", texto)
    pregunta_telefono = any(p in texto for p in PALABRAS_TELEFONO)
    es_contacto_empresa = any(c in palabras for c in CONTACTOS_CORPORATIVOS)

    if pregunta_telefono and not es_contacto_empresa:
        return "sensitive"

    for palabra in PALABRAS_OUT_OF_SCOPE:
        if palabra in texto:
            return "out_of_scope"

    return "ok"
