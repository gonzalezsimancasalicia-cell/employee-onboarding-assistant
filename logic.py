"""Logica principal del asistente."""

import json
import re
import unicodedata

from config import MAX_HISTORY, MAX_DOCS, MAX_FAQ, CONTACTOS
from context import seleccionar_contexto, cargar_docs
from gemini_client import llamar_llm
from prompts import construir_prompt_chat, construir_prompt_checklist
from validators import clasificar, validar


def respuesta_ok(mensaje: str, data: dict | None = None) -> dict:
    """Prepara una respuesta correcta."""

    return {
        "status": "ok",
        "mensaje": mensaje,
        "data": data or {},
    }


def respuesta_error(mensaje: str, errores: list[str]) -> dict:
    """Prepara una respuesta cuando ocurre un error."""

    return {
        "status": "error",
        "mensaje": mensaje,
        "data": {"errores": errores},
    }




def detectar_ambiguedad(mensaje: str) -> str | None:
    """Detecta consultas genericas que necesitan una aclaracion."""

    # Normalizamos mayusculas, acentos y signos
    texto = unicodedata.normalize("NFKD", mensaje.lower())

    texto = "".join(
        caracter
        for caracter in texto
        if not unicodedata.combining(caracter)
    )

    texto = "".join(
        caracter if caracter.isalnum() else " "
        for caracter in texto
    )

    texto = " ".join(texto.split())

    # Detectamos consultas sin un tipo de permiso concreto
    consultas_ambiguas = {
        "como solicito un permiso",
        "como pido un permiso",
        "como puedo solicitar un permiso",
        "como puedo pedir un permiso",
        "como tramito un permiso",
        "como se solicita un permiso",
        "necesito un permiso",
        "quiero solicitar un permiso",
        "quiero pedir un permiso",
    }

    if texto in consultas_ambiguas:
        return (
            "Que tipo de permiso necesitas? "
            "Por ejemplo, un permiso laboral, una ausencia "
            "o un permiso de acceso a una herramienta."
        )

    return None




def validar_referencias_chat(
    texto: str,
    docs: list[dict],
) -> list[str]:
    """Comprueba las referencias documentales de la respuesta."""

    # Buscamos identificadores con el formato de nuestros documentos
    referencias = set(
        re.findall(r"\bdoc_[a-zA-Z0-9_]+\b", texto)
    )

    ids_contexto = {doc["id"] for doc in docs}

    # Solo aceptamos referencias del contexto enviado al modelo
    referencias_invalidas = referencias - ids_contexto

    return [
        f"Referencia documental fuera del contexto: {referencia}"
        for referencia in sorted(referencias_invalidas)
    ]


def procesar_turno(state: dict, mensaje: str) -> dict:
    """Procesa una pregunta del empleado."""

    # Validamos y clasificamos antes de llamar al modelo
    try:
        errores = validar(mensaje)

        if errores:
            return respuesta_error("Input rechazado", errores)

        categoria = clasificar(mensaje)

    except Exception as error:
        # Si falla la seguridad, no llamamos al modelo
        return respuesta_error(
            "No se ha podido validar la consulta",
            [type(error).__name__],
        )

    if categoria != "ok":

        if categoria == "sensitive":
            if re.search(
                r"\b(?:acoso|hostig\w*|amedrent\w*|intimid\w*)\b",
                mensaje.lower(),
            ):
                texto = (
                    "Si estas sufriendo acoso o intimidacion laboral, "
                    f"contacta directamente con People ({CONTACTOS['people']}). "
                    "No necesitas acudir a la persona implicada. "
                    "No compartas datos privados fuera de canales autorizados."
                )
            else:
                texto = (
                    "No puedo proporcionar cifras salariales, bonus, equity "
                    "ni datos privados de otros empleados. "
                    "Si tu consulta es sobre tu propia retribucion, "
                    "consultalo en un 1:1 con tu manager o People."
                )

        elif categoria == "out_of_scope":
            texto = (
                "Solo puedo ayudarte con el onboarding "
                "de empleados de Bridge SA."
            )

        else:
            texto = "No puedo procesar esta consulta."

        # Rechazamos la consulta sin gastar tokens
        return respuesta_ok(
            "Rechazado sin llamar al modelo",
            {
                "respuesta": texto,
                "docs_usados": [],
                "metricas": None,
            },
        )

    # Recuperamos los datos del empleado y su dia de onboarding
    empleado = state.get("empleado", {})
    dia = state.get("dia_onboarding", 1)
    historial = state.get("messages", [])

    # Pedimos aclaraciones antes de recuperar documentos
    aclaracion = detectar_ambiguedad(mensaje)

    if aclaracion:
        # Guardamos la aclaracion para el siguiente turno
        state["messages"] = (
            historial + [
                {"role": "user", "text": mensaje},
                {"role": "assistant", "text": aclaracion},
            ]
        )[-MAX_HISTORY:]

        return respuesta_ok(
            "Aclaracion necesaria",
            {
                "respuesta": aclaracion,
                "docs_usados": [],
                "metricas": None,
            },
        )

    try:
        # Buscamos los documentos relacionados con la pregunta
        docs, faq = seleccionar_contexto(mensaje, empleado, dia)

        # Si la pregunta no recupera documentos, aprovechamos el historial
        # para entender posibles continuaciones de la consulta anterior
        if not docs and historial:
            ultima_pregunta = next(
                (
                    turno["text"]
                    for turno in reversed(historial)
                    if turno.get("role") == "user" and turno.get("text")
                ),
                "",
            )

            if ultima_pregunta:
                consulta_contextual = f"{ultima_pregunta} {mensaje}"

                docs, faq = seleccionar_contexto(
                    consulta_contextual,
                    empleado,
                    dia,
                )

        docs = docs[:MAX_DOCS]
        faq = faq[:MAX_FAQ]

        # Preparamos el prompt con toda la informacion necesaria
        prompt = construir_prompt_chat(
            empleado=empleado,
            dia=dia,
            docs=docs,
            faq=faq,
            historial=historial,
            pregunta=mensaje,
        )

        # Enviamos la consulta a Gemini
        texto, metricas = llamar_llm(prompt)

        # Revisamos las referencias antes de guardar la respuesta
        errores = validar_referencias_chat(texto, docs)

        if errores:
            return respuesta_error(
                "Respuesta con referencias no validas",
                errores,
            )

    except Exception as error:
        # Si algo falla, devolvemos un error controlado
        return respuesta_error(
            "No se ha podido completar la consulta",
            [type(error).__name__],
        )

    # Guardamos la pregunta y la respuesta en el historial
    historial.append({
        "role": "user",
        "text": mensaje,
    })

    historial.append({
        "role": "assistant",
        "text": texto,
    })

    # Conservamos solamente los ultimos cuatro turnos
    state["messages"] = historial[-MAX_HISTORY:]

    # Devolvemos la respuesta, los documentos y las metricas
    return respuesta_ok(
        "Turno completado",
        {
            "respuesta": texto,
            "docs_usados": [doc["id"] for doc in docs],
            "metricas": metricas,
        },
    )


def validar_checklist(
    checklist: dict,
    empleado: dict,
    dia: int,
    docs: list[dict],
) -> list[str]:
    """Comprueba que el checklist cumple el formato esperado."""

    errores = []

    # Comprobamos que hemos recibido un objeto JSON
    if not isinstance(checklist, dict):
        return ["El checklist debe ser un objeto JSON"]

    # Comprobamos que corresponde al empleado solicitado
    if checklist.get("empleado_id") != empleado.get("id"):
        errores.append("El ID del empleado no coincide")

    # Comprobamos que corresponde al dia solicitado
    if type(checklist.get("dia")) is not int or checklist["dia"] != dia:
        errores.append("El dia de onboarding no coincide")

    # Revisamos que las tareas sean una lista
    tareas = checklist.get("tareas")

    if not isinstance(tareas, list):
        errores.append("Las tareas deben ser una lista")
        return errores

    # Obtenemos los IDs de los documentos originales
    ids_originales = {doc["id"] for doc in cargar_docs()}

    # Obtenemos los IDs de los documentos enviados a Gemini
    ids_contexto = {doc["id"] for doc in docs}

    ids_tareas = set()

    # Revisamos cada tarea por separado
    for numero, tarea in enumerate(tareas, start=1):

        if not isinstance(tarea, dict):
            errores.append(f"Tarea {numero}: formato incorrecto")
            continue

        # Comprobamos que cada tarea tenga un ID unico
        id_tarea = tarea.get("id")

        if not isinstance(id_tarea, str) or not id_tarea.strip():
            errores.append(f"Tarea {numero}: falta el ID")

        elif id_tarea in ids_tareas:
            errores.append(f"Tarea {numero}: ID repetido")

        else:
            ids_tareas.add(id_tarea)

        # El titulo debe ser un texto no vacio
        titulo = tarea.get("titulo")

        if not isinstance(titulo, str) or not titulo.strip():
            errores.append(f"Tarea {numero}: titulo no valido")

        # La fuente debe existir y estar en el contexto enviado
        fuente = tarea.get("fuente_doc")

        if not isinstance(fuente, str):
            errores.append(f"Tarea {numero}: fuente no valida")

        elif fuente not in ids_originales:
            errores.append(f"Tarea {numero}: documento inexistente")

        elif fuente not in ids_contexto:
            errores.append(f"Tarea {numero}: documento fuera del contexto")

        # Las tareas nuevas siempre empiezan sin completar
        if tarea.get("completada") is not False:
            errores.append(f"Tarea {numero}: completada debe ser false")

    # Comprobamos el resumen del checklist
    resumen = checklist.get("mensaje_resumen")

    if not isinstance(resumen, str) or not resumen.strip():
        errores.append("El mensaje resumen no es valido")

    return errores


def generar_checklist(empleado: dict, dia: int) -> dict:
    """Genera las tareas del empleado para el dia indicado."""

    # Comprobamos que el dia esta dentro de la primera semana
    if type(dia) is not int or not 1 <= dia <= 5:
        return respuesta_error(
            "Dia de onboarding incorrecto",
            ["El dia debe estar entre 1 y 5"],
        )

    # Comprobamos que tenemos un empleado valido
    if not isinstance(empleado, dict) or not empleado.get("id"):
        return respuesta_error(
            "Empleado incorrecto",
            ["Falta el ID del empleado"],
        )

    try:
        # Buscamos los documentos necesarios para ese dia
        departamento = empleado.get("departamento", "")

        consulta = (
            f"Checklist onboarding dia {dia} "
            f"departamento {departamento}"
        )

        docs, faq = seleccionar_contexto(
            consulta,
            empleado,
            dia,
        )

        docs = docs[:MAX_DOCS]
        faq = faq[:MAX_FAQ]

        # Preparamos el prompt con los datos del empleado
        prompt = construir_prompt_checklist(
            empleado=empleado,
            dia=dia,
            docs=docs,
            faq=faq,
        )

        # Pedimos a Gemini una respuesta en formato JSON
        texto, metricas = llamar_llm(
            prompt,
            json_mode=True,
        )

        # Convertimos la respuesta en un objeto de Python
        checklist = json.loads(texto)

        # Revisamos el contenido antes de devolverlo
        errores = validar_checklist(
            checklist,
            empleado,
            dia,
            docs,
        )

        if errores:
            return respuesta_error(
                "Checklist no valido",
                errores,
            )

    except json.JSONDecodeError:
        # El modelo no ha devuelto un JSON correcto
        return respuesta_error(
            "Error en el formato JSON",
            ["No se ha podido leer el JSON del modelo"],
        )

    except Exception as error:
        # Controlamos posibles fallos de la API o de los datos
        return respuesta_error(
            "No se ha podido generar el checklist",
            [type(error).__name__],
        )

    # Devolvemos el checklist junto con sus fuentes y metricas
    return respuesta_ok(
        "Checklist generado",
        {
            "checklist": checklist,
            "docs_usados": [doc["id"] for doc in docs],
            "metricas": metricas,
        },
    )
