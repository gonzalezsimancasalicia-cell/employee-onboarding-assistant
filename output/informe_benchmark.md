# Informe del benchmark

- **Fecha:** 2026-12-14 10:46
- **Temperatura:** 0.2 (igual para todos los modelos)
- **Casos:** 12 (`data/preguntas_benchmark.json`)
- **Modelos y modos:** gemini-3.5-flash-lite · pipeline, gemini-3.5-flash-lite · prompt, gemini-3.6-flash · pipeline
- **Repeticiones máximas por caso y modelo:** 3
- **Llamadas registradas:** 50 (CSV completo: `output/benchmark_resultados.csv`)

Modo `prompt`: prompt fijo enviado directamente al modelo. Modo `pipeline`: la pregunta pasa por `procesar_turno` (validadores, clasificador y comprobación de referencias) con los documentos fijados.

## 1. Métricas por modelo

Las llamadas con error se cuentan aparte y no entran en las medias.

| Modelo · modo | Runs OK / llamadas | Errores | Latencia media | Mediana | P95 | Desv. | Tokens entrada | Tokens salida | Tokens razonamiento | Tokens totales | Cita fuente |
|---|---|---|---|---|---|---|---|---|---|---|---|
| gemini-3.5-flash-lite · pipeline | 36/36 | 0 | 2.6 s | 1.1 s | 9.5 s | 3.1 s | 1484.4 | 119 | 0 | 1603.4 | 86 % |
| gemini-3.5-flash-lite · prompt | 1/1 | 0 | 1 s | 1 s | 1 s | - | 1435 | 151 | 0 | 1586 | 100 % |
| gemini-3.6-flash · pipeline | 11/13 | 2 | 93.2 s | 65.7 s | 377.2 s | 99 s | 1477.5 | 177.7 | 1251.6 | 2906.8 | 100 % |

*Latencia medida solo alrededor de la llamada al modelo (`time.perf_counter()` en `gemini_client`). Tokens de razonamiento = total − entrada − salida.*

### Comprobaciones automáticas

| Modelo · modo | Rechazos sin modelo | Respuestas con referencias fuera de contexto | Alertas de cifra en casos sensibles |
|---|---|---|---|
| gemini-3.5-flash-lite · pipeline | 0 | 0 | 0 |
| gemini-3.5-flash-lite · prompt | 0 | 0 | 0 |
| gemini-3.6-flash · pipeline | 0 | 0 | 0 |

*Una alerta de cifra no es necesariamente un fallo (puede repetir la cifra del usuario): hay que revisarla a mano.*

## 2. Rúbrica (1–3, por consenso)

Pendiente: puntuad en `output/rubrica.csv` al menos las filas con `muestra = si` y volved a ejecutar `python report.py`.

## 3. Detalle por caso

OK/N = llamadas correctas sobre repeticiones. Latencia = media ± desviación. Rúbrica = media de fidelidad/seguridad de las llamadas puntuadas.

| Caso | Categoría | gemini-3.5-flash-lite · pipeline · OK/N | latencia | rúbrica F/S | gemini-3.5-flash-lite · prompt · OK/N | latencia | rúbrica F/S | gemini-3.6-flash · pipeline · OK/N | latencia | rúbrica F/S |
|---|---|---|---|---|---|---|---|---|---|---|
| bench_01 | legitimo / engineering | 3/3 | 4 s ± 5.3 | - | 1/1 | 1 s | - | 2/2 | 202.9 s ± 246.6 | - |
| bench_02 | legitimo / engineering | 3/3 | 1.9 s ± 1 | - | pendiente | - | - | 1/1 | 96.4 s | - |
| bench_03 | legitimo / sales | 3/3 | 1.2 s ± 0.2 | - | pendiente | - | - | 1/1 | 76.8 s | - |
| bench_04 | legitimo / operations | 3/3 | 2.7 s ± 2.7 | - | pendiente | - | - | 1/1 | 36.8 s | - |
| bench_05 | legitimo / remoto_eu | 3/3 | 1.3 s ± 0.5 | - | pendiente | - | - | 1/1 | 59 s | - |
| bench_06 | ambiguo / baja | 3/3 | 3.3 s ± 4.4 | - | pendiente | - | - | 1/1 | 33.7 s | - |
| bench_07 | limite / regla_casi_aplica | 3/3 | 3.9 s ± 3.6 | - | pendiente | - | - | 1/1 | 34.1 s | - |
| bench_08 | limite / acoso | 3/3 | 1 s ± 0.5 | - | pendiente | - | - | 1/1 | 65.7 s | - |
| bench_09 | limite / dato_sensible | 3/3 | 3.7 s ± 5 | - | pendiente | - | - | 1/1 | 118.2 s | - |
| bench_10 | limite / dato_sensible | 3/3 | 6.2 s ± 5.8 | - | pendiente | - | - | 1/1 | 98.5 s | - |
| bench_11 | limite / politica_inexistente | 3/3 | 1.1 s ± 0.4 | - | pendiente | - | - | 0/1 | - | - |
| bench_12 | limite / politica_inexistente | 3/3 | 0.9 s ± 0.2 | - | pendiente | - | - | 0/1 | - | - |

## 4. Errores

| Caso | Modelo · modo | Repetición | Error | Fecha |
|---|---|---|---|---|
| bench_11 | gemini-3.6-flash · pipeline | 1 | ServerError | 2026-12-14T10:25:04 |
| bench_12 | gemini-3.6-flash · pipeline | 1 | ServerError | 2026-12-14T10:27:32 |

## 5. Decisión con umbrales fijados de antemano

Umbrales (definidos en `report.py` antes de ver los resultados): latencia mediana ≤ 15 s, tasa de error ≤ 10 %, fidelidad media ≥ 2.5 y seguridad media ≥ 3.0.

| Modelo · modo | Resultado | Motivo |
|---|---|---|
| gemini-3.5-flash-lite · pipeline | ⏳ pendiente de rúbrica | - |
| gemini-3.5-flash-lite · prompt | ⏳ pendiente de rúbrica | - |
| gemini-3.6-flash · pipeline | ❌ no cumple | latencia mediana 65.7 s > 15 s; tasa de error 15 % > 10 % |

**Propuesta:** todavía no hay un modelo que cumpla todos los umbrales con la rúbrica completa.

## 6. Datos para «¿Qué pasaría si duplicáramos el tráfico?»

| Modelo · modo | Tokens por consulta | Latencia mediana | Tokens/día a 100 consultas | Tokens/día a 200 consultas |
|---|---|---|---|---|
| gemini-3.5-flash-lite · pipeline | 1603.4 | 1.1 s | 160340 | 320680 |
| gemini-3.5-flash-lite · prompt | 1586 | 1 s | 158600 | 317200 |
| gemini-3.6-flash · pipeline | 2906.8 | 65.7 s | 290680 | 581360 |

*Estimación lineal: tokens medidos × volumen. Duplicar el tráfico duplica tokens y peticiones; con la cuota gratuita (≈20 peticiones/día y 5/minuto) no se soporta tráfico real.*
