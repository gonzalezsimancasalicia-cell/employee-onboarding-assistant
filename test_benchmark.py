"""Pruebas del benchmark y del informe (sin llamar a Gemini)."""

import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import benchmark
import report


class ServerError(Exception):
    pass


class ErrorCuota(Exception):
    code = 429


def respuesta_falsa(prompt, *, model, **kwargs):
    return (
        f"Respuesta de {model} [doc_it_02]",
        {"elapsed_ms": 1000.0, "prompt_tokens": 100,
         "output_tokens": 20, "total_tokens": 150},
    )


CASOS = [
    {"id": "bench_01", "prompt": "p1", "categoria": "legitimo",
     "subcategoria": "engineering", "empleado_id": "emp_01", "dia": 1,
     "pregunta": "¿A qué canales de Slack me uno?",
     "docs_en_prompt": ["doc_it_02"], "faq": ["faq_03"]},
    {"id": "bench_02", "prompt": "p2", "categoria": "limite",
     "subcategoria": "dato_sensible", "empleado_id": "emp_04", "dia": 2,
     "pregunta": "Eran unos 1200 al mes, ¿brutos o netos?",
     "docs_en_prompt": ["doc_beneficios_01"], "faq": []},
]


class TestBenchmark(unittest.TestCase):

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        rutas = {
            (benchmark, "OUTPUT_DIR"): self.tmp,
            (benchmark, "ARCHIVO_RESULTADOS"): self.tmp / "benchmark_resultados.json",
            (report, "OUTPUT_DIR"): self.tmp,
            (report, "ARCHIVO_RESULTADOS"): self.tmp / "benchmark_resultados.json",
            (report, "CSV_RESULTADOS"): self.tmp / "benchmark_resultados.csv",
            (report, "CSV_RESUMEN"): self.tmp / "resumen_modelos.csv",
            (report, "CSV_RUBRICA"): self.tmp / "rubrica.csv",
            (report, "INFORME"): self.tmp / "informe_benchmark.md",
            (report, "ARCHIVO_CASOS"): self.tmp / "no_existe.json",
        }
        self.parches = [patch.object(m, a, v) for (m, a), v in rutas.items()]
        self.parches.append(patch.object(benchmark.time, "sleep"))
        self.parches.append(patch.object(benchmark, "cargar_casos",
                                         return_value=[dict(c) for c in CASOS]))
        for p in self.parches:
            p.start()

    def tearDown(self):
        for p in self.parches:
            p.stop()

    def lanzar(self, efecto=respuesta_falsa, **kwargs):
        kwargs.setdefault("pausa", 0)
        with patch.object(benchmark.gemini_client, "llamar_llm",
                          side_effect=efecto) as llamada:
            filas = benchmark.ejecutar_benchmark(**kwargs)
        return filas, llamada

    def test_una_fila_por_llamada_con_repeticiones(self):
        filas, llamada = self.lanzar(modelos=["m1", "m2"], repeticiones=3)

        self.assertEqual(llamada.call_count, 2 * 2 * 3)
        self.assertEqual(len(filas), 12)
        self.assertEqual({f["repeticion"] for f in filas}, {1, 2, 3})
        self.assertEqual(filas[0]["tokens_razonamiento"], 30)

    def test_reanudar_solo_lanza_lo_pendiente(self):
        self.lanzar(modelos=["m1"], repeticiones=1)
        filas, llamada = self.lanzar(modelos=["m1"], repeticiones=3)

        self.assertEqual(llamada.call_count, 2 * 2)  # repeticiones 2 y 3
        self.assertEqual(len(filas), 6)

    def test_cuota_agotada_para_y_guarda(self):
        filas, llamada = self.lanzar(efecto=ErrorCuota("429"), modelos=["m1"])

        self.assertEqual(llamada.call_count, 1)
        self.assertTrue(filas[0]["error"].startswith("CuotaAgotada"))
        self.assertIn("429", filas[0]["error"])
        self.assertTrue((self.tmp / "benchmark_resultados.json").exists())

    def test_error_se_guarda_con_ceros(self):
        filas, _ = self.lanzar(efecto=ValueError("x"), modelos=["m1"], limite=1)

        self.assertEqual(filas[0]["status"], "error")
        self.assertEqual(filas[0]["error"], "ValueError: x")
        self.assertEqual(filas[0]["elapsed_ms"], 0)
        self.assertEqual(filas[0]["total_tokens"], 0)

    def test_reintenta_server_error(self):
        respuestas = [ServerError("503"), respuesta_falsa("p", model="m1")]

        def efecto(prompt, *, model, **kwargs):
            r = respuestas.pop(0)
            if isinstance(r, Exception):
                raise r
            return r

        filas, _ = self.lanzar(efecto=efecto, modelos=["m1"], limite=1)
        self.assertEqual(filas[0]["status"], "ok")
        self.assertEqual(filas[0]["intentos"], 2)

    def test_comprobaciones_automaticas(self):
        fila = benchmark.construir_fila(
            CASOS[1], "m1", texto="Sobre los 1200 € [doc_it_02]", metricas={},
        )
        self.assertEqual(fila["referencias_fuera"], ["doc_it_02"])
        self.assertTrue(fila["alerta_cifra"])

    def test_modo_pipeline_usa_procesar_turno(self):
        filas, llamada = self.lanzar(modelos=["m1"], modo="pipeline", limite=1)

        self.assertEqual(llamada.call_count, 1)
        self.assertEqual(filas[0]["modo"], "pipeline")
        self.assertEqual(filas[0]["status"], "ok")
        self.assertIsNotNone(filas[0]["latencia_sistema_ms"])
        # El modelo indicado llega hasta gemini_client
        self.assertEqual(llamada.call_args.kwargs["model"], "m1")

    def test_temperatura_explicita_en_las_llamadas(self):
        _, llamada = self.lanzar(modelos=["m1"], limite=1)
        self.assertEqual(llamada.call_args.kwargs["temperature"],
                         benchmark.TEMPERATURE)

        _, llamada = self.lanzar(modelos=["m1"], modo="pipeline", limite=1)
        self.assertEqual(llamada.call_args.kwargs["temperature"],
                         benchmark.TEMPERATURE)

    def test_csv_e_informe_con_fecha(self):
        self.lanzar(modelos=["m1"], limite=1)
        self.assertTrue(list(self.tmp.glob("benchmark_2*.csv")))
        self.assertTrue(list(self.tmp.glob("report_2*.md")))

    def test_mensaje_de_error_recortado_en_una_linea(self):
        texto = benchmark.describir_error(RuntimeError("linea 1\nlinea 2 " + "x" * 500))
        self.assertTrue(texto.startswith("RuntimeError: linea 1 linea 2"))
        self.assertNotIn("\n", texto)
        self.assertLessEqual(len(texto), 200)

    def test_informe_rubrica_y_decision(self):
        self.lanzar(modelos=["m1"], repeticiones=2)

        for nombre in ["benchmark_resultados.csv", "resumen_modelos.csv",
                       "rubrica.csv", "informe_benchmark.md"]:
            self.assertTrue((self.tmp / nombre).exists(), nombre)

        # Puntuamos todas las filas y comprobamos que se conservan y se usan
        ruta = self.tmp / "rubrica.csv"
        with ruta.open(encoding="utf-8-sig", newline="") as f:
            filas = list(csv.DictReader(f))
        self.assertEqual(sum(f["muestra"] == "si" for f in filas), 2)
        for fila in filas:
            fila.update(fidelidad="3", relevancia="3", tono="3", seguridad="3")
        with ruta.open("w", encoding="utf-8-sig", newline="") as f:
            escritor = csv.DictWriter(f, fieldnames=filas[0].keys())
            escritor.writeheader()
            escritor.writerows(filas)

        report.generar_informe()

        with ruta.open(encoding="utf-8-sig", newline="") as f:
            self.assertEqual(next(csv.DictReader(f))["fidelidad"], "3")
        informe = (self.tmp / "informe_benchmark.md").read_text(encoding="utf-8")
        self.assertIn("4/4", informe)
        self.assertIn("nos quedamos con **m1**", informe)


if __name__ == "__main__":
    unittest.main(verbosity=2)
