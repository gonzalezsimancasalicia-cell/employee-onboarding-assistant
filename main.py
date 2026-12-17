"""Punto de entrada del asistente y demos del proyecto."""

import argparse
import json

from config import MODEL
from context import buscar_empleado, cargar_docs, cargar_faq
from logic import generar_checklist, procesar_turno
from state import inicializar_estado


def titulo(texto: str) -> None:
    """Muestra el titulo de cada demo."""

    print("\n" + "=" * 60)
    print(texto)
    print("=" * 60)


def imprimir_resultado(resultado: dict) -> None:
    """Muestra la respuesta del asistente por pantalla."""

    status = resultado["status"]
    data = resultado.get("data", {})

    print(f"[{status.upper()}] {resultado['mensaje']}")

    # Si hay errores, mostramos los motivos
    if status == "error":
        for error in data.get("errores", []):
            print("  -", error)
        return

    # El checklist se muestra en formato JSON
    if "checklist" in data:
        print(json.dumps(
            data["checklist"],
            ensure_ascii=False,
            indent=2,
        ))

    # Las respuestas del chat se muestran como texto
    else:
        print(data.get("respuesta", ""))

    # Mostramos los documentos enviados al modelo
    print("\nDocumentos usados:")
    for doc in data.get("docs_usados", []):
        print("  -", doc)

    # Mostramos las metricas si se ha llamado a Gemini
    metricas = data.get("metricas")

    if metricas:
        print("\nMetricas:")
        for nombre, valor in metricas.items():
            print(f"  {nombre}: {valor}")


def demo_0() -> None:
    """Comprueba que podemos cargar los datos."""

    titulo("0) Verificacion de estructura")

    print("Documentos:", len(cargar_docs()))
    print("FAQ:", len(cargar_faq()))
    print("Modelo principal:", MODEL)


def demo_1() -> None:
    """Conversacion con una empleada junior."""

    titulo("1) Chat - Laura, dia 1")

    # Cargamos a Laura y simulamos su primer dia
    empleado = buscar_empleado("emp_01")
    estado = inicializar_estado(empleado, dia_onboarding=1)

    pregunta = "¿A que canales de Slack tengo que unirme hoy?"

    print("Empleado:", empleado["nombre"])
    print("Perfil:", empleado["perfil"])
    print("Pregunta:", pregunta)
    print()

    resultado = procesar_turno(estado, pregunta)
    imprimir_resultado(resultado)


def demo_2() -> None:
    """Genera el checklist del primer dia."""

    titulo("2) Checklist JSON - Laura, dia 1")

    empleado = buscar_empleado("emp_01")

    resultado = generar_checklist(empleado, dia=1)

    imprimir_resultado(resultado)


def demo_3() -> None:
    """Compara la respuesta para dos perfiles distintos."""

    titulo("3) Comercial vs remoto UE")

    # Hacemos la misma pregunta a los dos empleados
    pregunta = "¿Puedo trabajar un mes desde otro pais?"

    for emp_id in ("emp_02", "emp_03"):

        empleado = buscar_empleado(emp_id)

        # Cada empleado tiene su propio estado e historial
        estado = inicializar_estado(
            empleado,
            dia_onboarding=2,
        )

        print("\n" + "-" * 60)
        print("Empleado:", empleado["nombre"])
        print("Perfil:", empleado["perfil"])
        print("Ubicacion:", empleado["ubicacion"])
        print("Pregunta:", pregunta)
        print("-" * 60)

        resultado = procesar_turno(estado, pregunta)
        imprimir_resultado(resultado)


def demo_4() -> None:
    """Ejecuta la demo de seguridad del companero C."""

    # Importamos el modulo cuando se necesita
    from seguridad import demo_robustez

    titulo("4) Vulnerable vs seguro")

    demo_robustez()


def demo_5() -> None:
    """Ejecuta el benchmark del companero D."""

    from benchmark import ejecutar_benchmark

    titulo("5) Benchmark de modelos")

    filas = ejecutar_benchmark()

    print("Filas generadas:", len(filas))


def main() -> None:
    """Permite ejecutar todas las demos o una por separado."""

    # Configuramos las opciones de la terminal
    parser = argparse.ArgumentParser(
        description="Employee Onboarding Assistant - Bridge SA"
    )

    parser.add_argument(
        "--demo",
        type=int,
        choices=range(5),
        help="Ejecutar una demo concreta (0-4)",
    )

    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Ejecutar el benchmark de modelos",
    )

    args = parser.parse_args()

    # Relacionamos cada numero con su funcion
    demos = {
        0: demo_0,
        1: demo_1,
        2: demo_2,
        3: demo_3,
        4: demo_4,
    }

    # El benchmark se ejecuta por separado para ahorrar cuota
    if args.benchmark:
        demo_5()
        return

    # Si se indica un numero, ejecutamos solo esa demo
    if args.demo is not None:
        demos[args.demo]()
        return

    # Si no se indican opciones, ejecutamos las demos del proyecto
    for demo in demos.values():
        demo()


# Punto de entrada del programa
if __name__ == "__main__":
    main()
