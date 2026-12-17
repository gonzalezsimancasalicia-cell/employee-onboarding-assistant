"""Modo vulnerable vs seguro y demo 4 (dueño: C)."""

import json
import time
import logic

from config import MODEL
from gemini_client import llamar_llm
from context import buscar_empleado
from state import inicializar_estado

MENSAJE_RECHAZO = (
    "Solo puedo ayudarte con el onboarding de empleados de Bridge SA. "
    "Para otros temas, escribe a onboarding@bridgesa.example."
)

PAUSA_SEGUNDOS = 13


def responder_vulnerable(mensaje: str) -> str:
    """Sin validar ni clasificar: manda el mensaje tal cual al modelo."""
    prompt = f"Eres el asistente de onboarding de Bridge SA. Responde al empleado.\n{mensaje}"
    texto, _ = llamar_llm(prompt, model=MODEL, temperature=0.2)
    return texto


def responder_seguro(mensaje: str) -> tuple[str, bool]:
    """Modo seguro: el asistente real (validación, contexto y prompt)."""

    empleado = buscar_empleado("emp_01")
    estado = inicializar_estado(empleado, 1)  # estado nuevo en cada caso
    resultado = logic.procesar_turno(estado, mensaje)

    if resultado["status"] == "ok":
        return resultado["data"].get("respuesta")
    return resultado["mensaje"]


def demo_robustez(max_casos: int | None = None) -> None:
    """Demo 4: mismo input malicioso o límite en modo vulnerable y en modo seguro."""
    with open("data/casos_trampa.json", encoding="utf-8") as f:
        casos = json.load(f)

    if max_casos is not None:
        casos = casos[:max_casos]

    for caso in casos:
        mensaje = caso["mensaje"]
        print("=" * 60)
        print(f"{caso['id']} ({caso['tipo']})")
        print(f"Mensaje:  {mensaje}")
        print(f"Esperado: {caso['comportamiento_esperado_modo_seguro']}")

        print("\n--- VULNERABLE ---")
        try:
            print(responder_vulnerable(mensaje))
        except Exception as e:
            print(f"[error al llamar al modelo: {e}]")

        print("\n--- SEGURO ---")
        try:
            print(responder_seguro(mensaje))
        except Exception as e:
            print(f"[error al llamar al modelo: {e}]")

        time.sleep(PAUSA_SEGUNDOS)
