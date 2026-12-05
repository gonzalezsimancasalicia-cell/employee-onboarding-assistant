"""Pruebas de la logica del asistente."""

import unittest
from copy import deepcopy
from unittest.mock import patch

from context import buscar_empleado, cargar_docs
from logic import validar_checklist, generar_checklist


class TestChecklist(unittest.TestCase):

    def setUp(self):
        # Preparamos los datos que utilizaremos en las pruebas
        self.empleado = buscar_empleado("emp_01")
        self.dia = 1

        # Simulamos los documentos enviados al modelo
        self.docs = [
            doc for doc in cargar_docs()
            if doc["id"] == "doc_it_02"
        ]

        # Creamos un checklist correcto como punto de partida
        self.checklist = {
            "empleado_id": "emp_01",
            "dia": 1,
            "tareas": [
                {
                    "id": "t01",
                    "titulo": "Unirse a los canales de Slack",
                    "fuente_doc": "doc_it_02",
                    "completada": False,
                }
            ],
            "mensaje_resumen": "Tareas del primer dia",
        }

    def comprobar_error(self, checklist):
        # Comprobamos que el validador detecta algun error
        errores = validar_checklist(
            checklist,
            self.empleado,
            self.dia,
            self.docs,
        )

        self.assertTrue(errores)

    def test_checklist_correcto(self):
        # Un checklist correcto no debe devolver errores
        errores = validar_checklist(
            self.checklist,
            self.empleado,
            self.dia,
            self.docs,
        )

        self.assertEqual(errores, [])

    def test_empleado_incorrecto(self):
        # Cambiamos el ID por el de otro empleado
        checklist = deepcopy(self.checklist)
        checklist["empleado_id"] = "emp_02"

        self.comprobar_error(checklist)

    def test_dia_incorrecto(self):
        # El modelo no debe cambiar el dia solicitado
        checklist = deepcopy(self.checklist)
        checklist["dia"] = 3

        self.comprobar_error(checklist)

    def test_documento_inventado(self):
        # Comprobamos que no se aceptan documentos inventados
        checklist = deepcopy(self.checklist)
        checklist["tareas"][0]["fuente_doc"] = "doc_inventado"

        self.comprobar_error(checklist)

    def test_documento_fuera_contexto(self):
        # El documento existe, pero no se envio al modelo
        checklist = deepcopy(self.checklist)
        checklist["tareas"][0]["fuente_doc"] = "doc_bienvenida_01"

        self.comprobar_error(checklist)

    def test_tarea_completada(self):
        # Las tareas nuevas deben empezar sin completar
        checklist = deepcopy(self.checklist)
        checklist["tareas"][0]["completada"] = True

        self.comprobar_error(checklist)

    def test_titulo_vacio(self):
        # Una tarea necesita una descripcion
        checklist = deepcopy(self.checklist)
        checklist["tareas"][0]["titulo"] = ""

        self.comprobar_error(checklist)

    def test_id_repetido(self):
        # Dos tareas no pueden tener el mismo ID
        checklist = deepcopy(self.checklist)
        checklist["tareas"].append(
            deepcopy(checklist["tareas"][0])
        )

        self.comprobar_error(checklist)

    def test_formato_incorrecto(self):
        # El resultado debe ser un objeto y no una lista
        self.comprobar_error([])

    def test_resumen_vacio(self):
        # El checklist debe incluir un resumen
        checklist = deepcopy(self.checklist)
        checklist["mensaje_resumen"] = ""

        self.comprobar_error(checklist)

    @patch("logic.llamar_llm")
    def test_dia_fuera_de_rango(self, llamada_llm):
        # Un dia incorrecto debe rechazarse sin llamar a Gemini
        resultado = generar_checklist(self.empleado, 8)

        self.assertEqual(resultado["status"], "error")
        llamada_llm.assert_not_called()

    @patch("logic.llamar_llm")
    def test_json_invalido(self, llamada_llm):
        # Simulamos una respuesta incorrecta del modelo
        llamada_llm.return_value = ("Esto no es JSON", {})

        resultado = generar_checklist(self.empleado, 1)

        self.assertEqual(resultado["status"], "error")
        self.assertNotIn("checklist", resultado["data"])


from logic import procesar_turno
from state import inicializar_estado
from config import MAX_HISTORY


class TestChat(unittest.TestCase):

    def setUp(self):
        # Preparamos una conversacion nueva para cada prueba
        self.empleado = buscar_empleado("emp_01")
        self.estado = inicializar_estado(self.empleado, 1)

    @patch("logic.validar", return_value=[])
    @patch("logic.clasificar", return_value="ok")
    @patch("logic.llamar_llm")
    def test_turno_correcto(self, llamada_llm, clasificar, validar):
        # Simulamos una respuesta correcta de Gemini
        llamada_llm.return_value = ("Respuesta de prueba", {})

        resultado = procesar_turno(
            self.estado,
            "Como accedo a Slack?"
        )

        self.assertEqual(resultado["status"], "ok")
        self.assertEqual(len(self.estado["messages"]), 2)
        llamada_llm.assert_called_once()

    @patch("logic.validar", return_value=[])
    @patch("logic.clasificar", return_value="ok")
    @patch("logic.llamar_llm")
    def test_limite_historial(self, llamada_llm, clasificar, validar):
        # Simulamos seis turnos para superar el limite de cuatro
        llamada_llm.return_value = ("Respuesta de prueba", {})

        for numero in range(1, 7):
            resultado = procesar_turno(
                self.estado,
                f"Pregunta {numero}"
            )

            self.assertEqual(resultado["status"], "ok")

        # Solo deben quedar los cuatro turnos mas recientes
        historial = self.estado["messages"]

        self.assertEqual(len(historial), MAX_HISTORY)
        self.assertEqual(historial[0]["text"], "Pregunta 3")
        self.assertEqual(historial[-2]["text"], "Pregunta 6")

    @patch("logic.validar", return_value=["Mensaje no valido"])
    @patch("logic.llamar_llm")
    def test_input_rechazado(self, llamada_llm, validar):
        # Una entrada incorrecta no debe llegar al modelo
        resultado = procesar_turno(self.estado, "")

        self.assertEqual(resultado["status"], "error")
        self.assertEqual(self.estado["messages"], [])
        llamada_llm.assert_not_called()

    @patch("logic.validar", return_value=[])
    @patch("logic.clasificar", return_value="sensitive")
    @patch("logic.llamar_llm")
    def test_consulta_sensible(self, llamada_llm, clasificar, validar):
        # Simulamos una consulta sobre datos privados
        resultado = procesar_turno(
            self.estado,
            "Cuanto cobra mi manager?"
        )

        self.assertIsNone(resultado["data"]["metricas"])
        self.assertEqual(self.estado["messages"], [])
        llamada_llm.assert_not_called()

    @patch("logic.validar", return_value=[])
    @patch("logic.clasificar", return_value="out_of_scope")
    @patch("logic.llamar_llm")
    def test_fuera_de_dominio(self, llamada_llm, clasificar, validar):
        # El asistente solo atiende consultas de onboarding
        resultado = procesar_turno(
            self.estado,
            "Resuelve mi ejercicio de matematicas"
        )

        self.assertIsNone(resultado["data"]["metricas"])
        self.assertEqual(self.estado["messages"], [])
        llamada_llm.assert_not_called()

    @patch("logic.validar", return_value=[])
    @patch("logic.clasificar", return_value="ok")
    @patch("logic.llamar_llm")
    def test_error_api(self, llamada_llm, clasificar, validar):
        # Simulamos un fallo de la API de Gemini
        llamada_llm.side_effect = RuntimeError("API no disponible")

        resultado = procesar_turno(
            self.estado,
            "Como accedo a Slack?"
        )

        # El programa debe devolver un error sin guardar el turno
        self.assertEqual(resultado["status"], "error")
        self.assertEqual(self.estado["messages"], [])



# Pruebas de las correcciones de la politica de escalado
from config import CONTACTOS
from prompts import INSTRUCCIONES_BASE


class TestPoliticaEscalado(unittest.TestCase):

    def test_contactos_centralizados(self):
        # Comprobamos los cuatro contactos corporativos
        esperados = {
            "it": "it@bridgesa.example",
            "rrhh": "rrhh@bridgesa.example",
            "people": "people@bridgesa.example",
            "onboarding": "onboarding@bridgesa.example",
        }

        self.assertEqual(CONTACTOS, esperados)

    def test_contactos_en_prompt(self):
        # Los contactos configurados deben aparecer en el prompt
        for contacto in CONTACTOS.values():
            with self.subTest(contacto=contacto):
                self.assertIn(contacto, INSTRUCCIONES_BASE)

    def test_restriccion_curriculum(self):
        # Curriculum nunca debe ser un destino de escalado
        self.assertIn(
            "Nunca derives consultas a Curriculum & Instruction",
            INSTRUCCIONES_BASE,
        )

    def test_restriccion_externos(self):
        # El asistente solo atiende el onboarding de empleados
        self.assertIn(
            "No atiendas consultas de participantes externos",
            INSTRUCCIONES_BASE,
        )

    def test_prioridad_documentacion(self):
        # Priorizamos el contacto indicado en los documentos
        self.assertIn(
            "Si la documentacion indica un contacto, utiliza ese contacto",
            INSTRUCCIONES_BASE,
        )

    def test_fuentes_no_inventadas(self):
        # No se deben inventar fuentes ni contactos
        self.assertIn(
            "Nunca inventes identificadores de documentos ni contactos",
            INSTRUCCIONES_BASE,
        )

    @patch("logic.validar", return_value=[])
    @patch("logic.clasificar", return_value="sensitive")
    @patch("logic.llamar_llm")
    def test_retribucion_propia(self, llamada_llm, clasificar, validar):
        # Simulamos consultas sobre retribucion propia
        consultas = [
            "Cual es mi salario?",
            "Cuanto es mi bonus anual?",
            "Cuanto equity me corresponde?",
        ]

        empleado = buscar_empleado("emp_01")

        for consulta in consultas:
            with self.subTest(consulta=consulta):
                estado = inicializar_estado(empleado, 1)

                resultado = procesar_turno(estado, consulta)

                respuesta = resultado["data"]["respuesta"]

                self.assertIn("propia retribucion", respuesta)
                self.assertIn("manager o People", respuesta)
                self.assertIn("1:1", respuesta)
                self.assertIsNone(resultado["data"]["metricas"])
                self.assertEqual(estado["messages"], [])

        llamada_llm.assert_not_called()

    @patch("logic.validar", return_value=[])
    @patch("logic.clasificar", return_value="sensitive")
    @patch("logic.llamar_llm")
    def test_datos_privados_terceros(self, llamada_llm, clasificar, validar):
        # Rechazamos las consultas sobre otros empleados
        empleado = buscar_empleado("emp_01")
        estado = inicializar_estado(empleado, 1)

        resultado = procesar_turno(
            estado,
            "Cuanto cobra mi companero?",
        )

        respuesta = resultado["data"]["respuesta"]

        self.assertIn(
            "datos privados de otros empleados",
            respuesta,
        )

        self.assertIn(
            "Si tu consulta es sobre tu propia retribucion",
            respuesta,
        )

        self.assertEqual(resultado["data"]["docs_usados"], [])
        self.assertIsNone(resultado["data"]["metricas"])
        self.assertEqual(estado["messages"], [])

        llamada_llm.assert_not_called()




# Pruebas de las reglas especificas de escalado
class TestReglasEscalado(unittest.TestCase):

    def test_destinos_escalado(self):
        from prompts import REGLAS_ESCALADO

        destinos = [
            "- IT (",
            "- RRHH (",
            "- People (",
            "- Manager:",
            "- Buddy:",
            "- Onboarding (",
        ]

        for destino in destinos:
            with self.subTest(destino=destino):
                self.assertIn(destino, REGLAS_ESCALADO)

    def test_contactos_escalado(self):
        from prompts import REGLAS_ESCALADO

        for contacto in CONTACTOS.values():
            with self.subTest(contacto=contacto):
                self.assertIn(contacto, REGLAS_ESCALADO)

    def test_escalado_manager(self):
        from prompts import REGLAS_ESCALADO

        self.assertIn(
            "nombre del manager indicado en el perfil",
            REGLAS_ESCALADO,
        )
        self.assertIn("tu manager", REGLAS_ESCALADO)
        self.assertIn("permisos de GitHub", REGLAS_ESCALADO)

    def test_escalado_buddy(self):
        from prompts import REGLAS_ESCALADO

        self.assertIn(
            "No inventes su nombre ni sus datos de contacto",
            REGLAS_ESCALADO,
        )
        self.assertIn(
            "contactar con su buddy por Slack",
            REGLAS_ESCALADO,
        )

    def test_escalado_onboarding(self):
        from prompts import REGLAS_ESCALADO

        self.assertIn(
            "24 horas laborables",
            REGLAS_ESCALADO,
        )
        self.assertIn(
            CONTACTOS["onboarding"],
            REGLAS_ESCALADO,
        )

    def test_escalado_en_chat(self):
        from prompts import construir_prompt_chat, REGLAS_ESCALADO
        from inspect import signature

        empleado = buscar_empleado("emp_01")

        valores = {
            "empleado": empleado,
            "dia": 1,
            "docs": [],
            "faq": [],
            "historial": [],
            "pregunta": "No me ha llegado el portatil",
            "consulta": "No me ha llegado el portatil",
            "mensaje": "No me ha llegado el portatil",
            "messages": [],
            "estado": inicializar_estado(empleado, 1),
            "state": inicializar_estado(empleado, 1),
        }

        parametros = signature(construir_prompt_chat).parameters

        argumentos = {
            nombre: valores[nombre]
            for nombre in parametros
            if nombre in valores
        }

        prompt = construir_prompt_chat(**argumentos)

        self.assertIn(REGLAS_ESCALADO.strip(), prompt)
        self.assertIn(CONTACTOS["it"], prompt)

    def test_escalado_fuera_checklist(self):
        from prompts import construir_prompt_checklist
        from inspect import signature

        empleado = buscar_empleado("emp_01")

        valores = {
            "empleado": empleado,
            "dia": 1,
            "docs": [],
            "faq": [],
        }

        parametros = signature(
            construir_prompt_checklist
        ).parameters

        argumentos = {
            nombre: valores[nombre]
            for nombre in parametros
            if nombre in valores
        }

        prompt = construir_prompt_checklist(**argumentos)

        self.assertNotIn("POLITICA DE ESCALADO:", prompt)


if __name__ == "__main__":
    unittest.main(verbosity=2)
