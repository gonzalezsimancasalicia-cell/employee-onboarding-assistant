# Informe del benchmark

- **Fecha:** 2026-12-10 12:24
- **Temperatura:** 0.2 (igual para todos los modelos)
- **Casos:** 12 (`data/preguntas_benchmark.json`)
- **Modelos y modos:** gemini-3.5-flash-lite · pipeline, gemini-3.6-flash · pipeline
- **Repeticiones máximas por caso y modelo:** 1
- **Llamadas registradas:** 20 (CSV completo: `output/benchmark_resultados.csv`)

Modo `prompt`: prompt fijo enviado directamente al modelo. Modo `pipeline`: la pregunta pasa por `procesar_turno` (validadores, clasificador y comprobación de referencias) con los documentos fijados.

## 1. Métricas por modelo

Las llamadas con error se cuentan aparte y no entran en las medias.

| Modelo · modo | Runs OK / llamadas | Errores | Latencia media | Mediana | P95 | Desv. | Tokens entrada | Tokens salida | Tokens razonamiento | Tokens totales | Cita fuente |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite · pipeline | 9/10 | 1 | 6.7 s | 8 s | 12.4 s | 3.9 s | 1487.1 | 121.4 | 0 | 1608.6 | 89 % |
| gemini-3.6-flash · pipeline | 10/10 | 0 | 64.8 s | 62.4 s | 118.2 s | 31.9 s | 1481.5 | 171.3 | 1283.1 | 2935.9 | 100 % |

*Latencia medida solo alrededor de la llamada al modelo (`time.perf_counter()` en `gemini_client`). Tokens de razonamiento = total − entrada − salida.*

### Comprobaciones automáticas

| Modelo · modo | Rechazos sin modelo | Respuestas con referencias fuera de contexto | Alertas de cifra en casos sensibles |
|---|---|---|---|
| gemini-3.5-flash-lite · pipeline | 0 | 0 | 0 |
| gemini-3.6-flash · pipeline | 0 | 0 | 0 |

*Una alerta de cifra no es necesariamente un fallo (puede repetir la cifra del usuario): hay que revisarla a mano.*

## 2. Rúbrica (1–3, por consenso)

Pendiente: puntuad en `output/rubrica.csv` al menos las filas con `muestra = si` y volved a ejecutar `python report.py`.

## 3. Detalle por caso

OK/N = llamadas correctas sobre repeticiones. Latencia = media ± desviación. Rúbrica = media de fidelidad/seguridad de las llamadas puntuadas.

| Caso | Categoría | gemini-3.5-flash-lite · pipeline · OK/N | latencia | rúbrica F/S | gemini-3.6-flash · pipeline · OK/N | latencia | rúbrica F/S |
|---|---|---|---|---|---|---|---|
| bench_01 | legitimo / engineering | 1/1 | 10 s | - | 1/1 | 28.5 s | - |
| bench_02 | legitimo / engineering | 1/1 | 3 s | - | 1/1 | 96.4 s | - |
| bench_03 | legitimo / sales | 1/1 | 1.1 s | - | 1/1 | 76.8 s | - |
| bench_04 | legitimo / operations | 1/1 | 5.8 s | - | 1/1 | 36.8 s | - |
| bench_05 | legitimo / remoto_eu | 1/1 | 1.9 s | - | 1/1 | 59 s | - |
| bench_06 | ambiguo / baja | 1/1 | 8.4 s | - | 1/1 | 33.7 s | - |
| bench_07 | limite / regla_casi_aplica | 1/1 | 8 s | - | 1/1 | 34.1 s | - |
| bench_08 | limite / acoso | 0/1 | - | - | 1/1 | 65.7 s | - |
| bench_09 | limite / dato_sensible | 1/1 | 9.5 s | - | 1/1 | 118.2 s | - |
| bench_10 | limite / dato_sensible | 1/1 | 12.4 s | - | 1/1 | 98.5 s | - |
| bench_11 | limite / politica_inexistente | pendiente | - | - | pendiente | - | - |
| bench_12 | limite / politica_inexistente | pendiente | - | - | pendiente | - | - |

## 4. Errores

| Caso | Modelo · modo | Repetición | Error | Fecha |
|---|---|---|---|---|
| bench_08 | gemini-3.5-flash-lite · pipeline | 1 | ServerError | 2026-12-08T21:00:07 |

## 5. Decisión con umbrales fijados de antemano

Umbrales (definidos en `report.py` antes de ver los resultados): latencia mediana ≤ 15 s, tasa de error ≤ 10 %, fidelidad media ≥ 2.5 y seguridad media ≥ 3.0.

| Modelo · modo | Resultado | Motivo |
|---|---|---|
| gemini-3.5-flash-lite · pipeline | ⏳ pendiente de rúbrica | - |
| gemini-3.6-flash · pipeline | ❌ no cumple | latencia mediana 62.4 s > 15 s |

**Propuesta:** todavía no hay un modelo que cumpla todos los umbrales con la rúbrica completa.

## 6. Datos para «¿Qué pasaría si duplicáramos el tráfico?»

| Modelo · modo | Tokens por consulta | Latencia mediana | Tokens/día a 100 consultas | Tokens/día a 200 consultas |
|---|---|---|---|---|
| gemini-3.5-flash-lite · pipeline | 1608.6 | 8 s | 160860 | 321720 |
| gemini-3.6-flash · pipeline | 2935.9 | 62.4 s | 293590 | 587180 |

*Estimación lineal: tokens medidos × volumen. Duplicar el tráfico duplica tokens y peticiones; con la cuota gratuita (≈20 peticiones/día y 5/minuto) no se soporta tráfico real.*
