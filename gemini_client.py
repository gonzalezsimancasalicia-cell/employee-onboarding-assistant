"""Gestion de las llamadas al modelo de Gemini."""

import json
from time import perf_counter

from google.genai import types
from config import MODEL, TEMPERATURE
from gemini_auth import obtener_cliente


def llamar_llm(
    prompt: str,
    *,
    model: str = MODEL,
    temperature: float = TEMPERATURE,
    json_mode: bool = False,
) -> tuple[str, dict]:
    """Devuelve la respuesta del modelo y sus metricas."""

    # Obtenemos el cliente de Gemini
    client = obtener_cliente()

    # Elegimos el formato de respuesta segun el tipo de consulta
    # El chat devuelve texto y el checklist devuelve JSON
    configuracion = types.GenerateContentConfig(
        temperature=temperature,
        response_mime_type=(
            "application/json" if json_mode else "text/plain"
        ),
    )

    # Empezamos a medir el tiempo antes de llamar al modelo
    inicio = perf_counter()

    respuesta = client.models.generate_content(
        model=model,
        contents=prompt,
        config=configuracion,
    )

    # Calculamos el tiempo de respuesta en milisegundos
    elapsed_ms = round(
        (perf_counter() - inicio) * 1000, 2
    )

    texto = respuesta.text

    # Evitamos devolver una respuesta vacia
    if not texto or not texto.strip():
        raise ValueError("El modelo ha devuelto una respuesta vacia")

    # Si pedimos un JSON, comprobamos que se pueda leer
    if json_mode:
        json.loads(texto)

    # Recuperamos los datos de consumo de tokens
    uso = respuesta.usage_metadata

    # Guardamos las metricas que utilizaremos en el benchmark
    metricas = {
        "elapsed_ms": elapsed_ms,
        "prompt_tokens": uso.prompt_token_count if uso else None,
        "output_tokens": uso.candidates_token_count if uso else None,
        "total_tokens": uso.total_token_count if uso else None,
    }

    return texto, metricas
