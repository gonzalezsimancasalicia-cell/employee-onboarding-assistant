"""Conexion con la API de Gemini."""

from google import genai
from dotenv import dotenv_values
from config import BASE_DIR


def obtener_cliente() -> genai.Client:
    """Devuelve el cliente de Gemini."""

    # Leemos la clave desde el .env de nuestro proyecto
    variables = dotenv_values(BASE_DIR / ".env")
    api_key = variables.get("GEMINI_API_KEY")

    # Comprobamos que la clave existe antes de continuar
    if not api_key or not api_key.strip():
        raise ValueError(
            "No se ha encontrado GEMINI_API_KEY en el archivo .env"
        )

    # Creamos el cliente para hacer las llamadas a Gemini
    return genai.Client(api_key=api_key)
