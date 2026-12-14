"""Configuracion general del asistente."""

from pathlib import Path


# Modelo principal para desarrollar el asistente
MODEL = "gemini-3.5-flash-lite"

# Modelos que compararemos en el benchmark
MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

# Temperatura baja para obtener respuestas mas consistentes
TEMPERATURE = 0.2

# Limites de entrada y de contexto
MAX_INPUT_CHARS = 2_000
MAX_DOCS = 3
MAX_FAQ = 2

# Guardamos como maximo 4 turnos de conversacion (8 mensajes)
MAX_HISTORY = 8

# Rutas de las carpetas del proyecto
BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "output"

# Contactos internos de Bridge SA
CONTACTOS = {
    "it": "it@bridgesa.example",
    "rrhh": "rrhh@bridgesa.example",
    "people": "people@bridgesa.example",
    "onboarding": "onboarding@bridgesa.example",
}
