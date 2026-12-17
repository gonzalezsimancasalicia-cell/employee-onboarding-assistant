"""Estado de sesión: empleado, día de onboarding e historial (dueño: A).

Formato de cada mensaje (el mismo que usa logic.py):
    {"role": "user" | "assistant", "text": "..."}
El historial guarda como máximo MAX_HISTORY mensajes (8 = 4 turnos).
"""

from config import MAX_HISTORY


def inicializar_estado(empleado: dict, dia_onboarding: int = 1) -> dict:
    """Crea el estado de una sesión nueva: empleado, día e historial vacío."""
    return {
        "empleado": empleado,
        "dia_onboarding": dia_onboarding,
        "messages": [],
    }


def anadir_mensaje(state: dict, role: str, text: str) -> dict:
    """Añade un mensaje al historial y descarta los más antiguos."""
    mensajes = state.setdefault("messages", [])
    mensajes.append({"role": role, "text": text})
    state["messages"] = mensajes[-MAX_HISTORY:]
    return state


def ultimos_mensajes(state: dict, maximo: int = MAX_HISTORY) -> list[dict]:
    """Devuelve una copia de los últimos mensajes (los más recientes al final)."""
    if maximo <= 0:
        return []
    return list(state.get("messages", []))[-maximo:]
