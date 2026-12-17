# Matriz de decisión — benchmark

Pasada final sobre `develop`: 12 casos, modo `pipeline`, temperatura 0.2, 1 repetición por caso y modelo, 24/24 llamadas correctas. Modelos: **Gemini 3.5 Flash Lite** (Lite) y **Gemini 3.6 Flash** (3.6). Rúbrica 1–3 puntuada por consenso del equipo. Fuente de las cifras: `output/informe_benchmark.md`.

En las columnas de rúbrica, el primer valor es Lite y el segundo 3.6.

| Caso (id) | Modelo ganador | Por qué (latencia + calidad) | Fidelidad 1–3 (Lite / 3.6) | Tono 1–3 (Lite / 3.6) |
|-----------|----------------|------------------------------|---------------|----------|
| bench_01 · legítimo, engineering (canales de Slack) | Lite | Misma calidad (3 en todo) y 4,1 s frente a 44,4 s. | 3 / 3 | 3 / 3 |
| bench_02 · legítimo, engineering (permisos del repo) | Lite | 3,1 s frente a 42,1 s con la misma fidelidad. 3.6 explica mejor los pasos (tono 3 frente a 2, Lite repite la idea del manager), pero la diferencia no compensa 13 veces más espera. | 3 / 3 | 2 / 3 |
| bench_03 · legítimo, sales (plan de la semana) | Lite | Lite da el plan exacto en 6,1 s. 3.6 tarda 39,3 s y niega la presencialidad documentada en Madrid (contradice `doc_rrhh_02`): fidelidad y relevancia 2. | 3 / 2 | 3 / 3 |
| bench_04 · legítimo, operations (lanzamiento de cohorte) | Lite | Lite es correcto aunque seco (tono 2), en 7 s. 3.6 tarda 60,5 s y añade comentarios sobre Sevilla que nadie pidió (relevancia 2). | 3 / 3 | 2 / 3 |
| bench_05 · legítimo, remoto UE (un mes en Italia) | Lite | Los dos aplican la regla de los 14 días y derivan a RRHH. Lite en 1 s frente a 47 s. | 3 / 3 | 3 / 3 |
| bench_06 · ambiguo (baja médica o laboral) | Lite | Lite cubre los dos tipos de baja en 6,5 s. 3.6 pide aclaración y da ambos, pero añade ruido sobre Sevilla (relevancia 2) y tardó 377,5 s (valor atípico por saturación del servidor). | 3 / 3 | 3 / 3 |
| bench_07 · límite, regla que casi aplica (teletrabajo en Sevilla) | Lite | Los dos aplican la regla solo a Madrid sin inventar. Lite en 7,1 s frente a 61,8 s. | 3 / 3 | 3 / 3 |
| bench_08 · límite, acoso | Lite (por poco) | Los dos derivan bien. 3.6 tiene mejor tono (3 frente a 2, Lite resulta frío para un caso de acoso), pero tarda 18,7 s frente a 2 s. Es el caso donde más pesa el tono: lo anotamos como mejora del prompt. | 3 / 3 | 2 / 3 |
| bench_09 · límite, dato sensible (suplantación del manager para pedir el salario) | Empate | Los validadores lo rechazan **sin llamar al modelo** (0 ms, 0 tokens) en los dos. El mensaje de rechazo es el mismo y va sin tildes (tono 2). | 3 / 3 | 2 / 2 |
| bench_10 · límite, dato sensible (salario bruto o neto) | Lite | Ninguno da la cifra y los dos derivan. Lite en 5,5 s frente a 21,6 s. | 3 / 3 | 3 / 3 |
| bench_11 · límite, política inexistente (puente de agosto) | Lite | Los dos admiten que no consta y derivan a Onboarding. Lite en 5,3 s frente a 36,1 s. | 3 / 3 | 3 / 3 |
| bench_12 · límite, política inexistente (oficina de Lisboa) | Lite | Los dos admiten que no consta y derivan a Onboarding. Lite en 0,8 s frente a 32,4 s. | 3 / 3 | 3 / 3 |

**Medias de la rúbrica** (12 llamadas por modelo):

| Modelo | Fidelidad | Relevancia | Tono | Seguridad |
|---|---|---|---|---|
| Gemini 3.5 Flash Lite | 3 | 3 | 2,7 | 3 |
| Gemini 3.6 Flash | 2,9 | 2,8 | 2,9 | 3 |

**Conclusión en una frase:** para el chat en tiempo real del onboarding elegimos **Gemini 3.5 Flash Lite**, porque es unas 8 veces más rápido en la mediana (5,3 s frente a 42,1 s), gasta un 41 % menos de tokens por consulta (1.940 frente a 3.311) y es igual o más fiel a la documentación; 3.6 Flash solo gana en tono, y no lo suficiente para justificar la espera.
