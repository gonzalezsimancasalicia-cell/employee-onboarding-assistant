# Recomendación — Employee Onboarding Assistant

## Caso de uso

Nuestro asistente acompaña a las personas recién incorporadas a Bridge SA en sus primeros días: responde sus dudas con la documentación interna y las FAQ de onboarding, adapta la respuesta a su departamento, perfil y día de onboarding, genera el checklist de cada día en JSON y deriva a People, IT, al manager o a onboarding@bridgesa.example cuando la información no consta. **No** da datos salariales ni personales de nadie, no atiende a participantes externos de los programas formativos, no inventa políticas que no están en los documentos y no sustituye a RRHH en temas delicados como el acoso o las bajas: en esos casos deriva.

## ¿Por qué un LLM de texto y no otra familia de modelo?

Las preguntas llegan en lenguaje natural, con formas muy distintas de pedir lo mismo, y la respuesta tiene que ser texto adaptado al perfil (o un JSON con el checklist). La documentación cambia y no tenemos datos etiquetados, así que un clasificador entrenado no sirve, y un modelo de embeddings por sí solo encontraría documentos pero no redactaría la respuesta ni sabría derivar. No hay imágenes ni voz, así que tampoco tienen sentido esos modelos. Varias partes se resuelven **sin modelo**: la selección de documentos (`context.py`, por departamento y palabras clave) y las reglas de rechazo (`validators.py` y `seguridad.py`). En el benchmark, la suplantación para pedir un salario (bench_09) se rechazó sin llamar al modelo: 0 ms y 0 tokens.

## Modelo recomendado para producción

**`gemini-3.5-flash-lite`** para el chat en tiempo real, con temperatura 0.2.

Cumple todos los umbrales que fijamos en `report.py` antes de ver los resultados (latencia mediana ≤ 15 s, tasa de error ≤ 10 %, fidelidad media ≥ 2,5 y seguridad media ≥ 3): 12/12 respuestas correctas, mediana de 5,3 s, fidelidad 3, seguridad 3 y 1.940 tokens por consulta. `gemini-3.6-flash` no cumple el umbral de latencia (mediana de 42,1 s).

## Modelo alternativo (opcional)

`gemini-3.6-flash` podría usarse para generar los checklists en batch (por ejemplo, de noche), donde la latencia no importa y su mejor tono podría aportar algo. Es solo una hipótesis: el benchmark no midió el checklist JSON, así que antes habría que comprobar que sus checklists pasan la validación de `fuente_doc` igual que los de Flash Lite. Mientras tanto usamos Flash Lite para todo.

## Trade-off principal

**Ganamos** velocidad y ahorro: la mediana es unas 8 veces menor (5,3 s frente a 42,1 s) y gastamos un 41 % menos de tokens (1.940 frente a 3.311 por consulta), sobre todo porque Flash Lite no usa tokens de razonamiento (3.6 Flash gasta 1.292 por consulta, el 39 % de su total). La fidelidad a los documentos no empeora: Flash Lite saca 3 en todos los casos, mientras que 3.6 Flash niega en bench_03 la presencialidad que el documento `doc_rrhh_02` establece en Madrid.

**Perdemos** algo de tono: 2,7 frente a 2,9 de media. Flash Lite resulta seco o frío en bench_02, bench_04 y bench_08 (acoso). Lo compensaremos ajustando el prompt para los casos sensibles, no cambiando de modelo.

## ¿Qué pasaría si duplicáramos el tráfico?

El coste en tokens crece de forma lineal: tokens por consulta × consultas. Con Flash Lite (1.940 tokens por consulta) pasaríamos de unos 194.000 tokens al día con 100 consultas a unos 388.000 con 200; con 3.6 Flash, de 331.000 a 662.000, casi el doble que Flash Lite para el mismo tráfico. Unos 1.833 de esos tokens son de entrada (los documentos y FAQ que enviamos como contexto), así que la palanca para ahorrar es enviar menos contexto, no acortar respuestas. Esta estimación es por pregunta suelta: en una conversación con historial de 4 turnos cada llamada lleva más entrada, así que el consumo real sería algo mayor. Las preguntas que rechazan los validadores no gastan tokens. El límite real no son los tokens sino las peticiones: la cuota gratuita (unas 20 peticiones al día y 5 por minuto) no soporta ni siquiera las 100 consultas al día de partida, así que con tráfico real habría que pasar a la capa de pago y repartir los picos con colas y reintentos. Además, el benchmark mostró que con el servidor saturado la latencia de Flash Lite sube (5,3 s en la pasada final frente a unos 0,9 s en pruebas anteriores) y aparecen errores `ServerError`; con el doble de tráfico ese efecto se notaría más, y con 3.6 Flash, que ya tarda 42 s de mediana, la experiencia sería inaceptable.

## Riesgo o condición

En la pasada final la tasa de error quedó en 0 % porque los reintentos salvaron todos, pero en una pasada anterior sin reintentos suficientes 3.6 Flash acabó con 2 `ServerError` (15 % de error), por encima del umbral del 10 %. Son fallos del servidor y no del modelo, pero para el usuario cuentan igual, por eso los incluimos en la tasa de error.

No usaríamos Flash Lite (ni ningún modelo) en producción con la cuota gratuita: hubo 4 `ServerError` por saturación del servidor en una pasada de solo 24 llamadas, aunque los reintentos los salvaron todos. Antes de desplegar validaríamos:

- Más repeticiones (al menos 3 por caso) y en distintas horas, porque cada caso se midió una sola vez.
- El tono en los casos sensibles (acoso, bajas), con un ajuste del prompt y una nueva pasada de rúbrica.
- El mensaje de rechazo de los validadores, que hoy sale sin tildes.
- Que la fidelidad se mantiene en las preguntas de presencialidad por oficina (Madrid y Sevilla), que es donde 3.6 Flash falló.

Si en esas pruebas Flash Lite bajara de 3 en seguridad o de 2,5 en fidelidad, no lo desplegaríamos.

## Bonus (opcional) · Resumen del historial

El asistente guarda los 4 últimos turnos y descarta los anteriores. Resumir los turnos antiguos con el propio LLM permitiría mantener el hilo de conversaciones largas con pocos tokens (un resumen de 100–200 tokens en lugar de varios turnos completos). A cambio, cada resumen es una llamada extra (más latencia, más tokens y otra petición de la cuota, que es nuestro límite más estricto), se puede perder detalle o introducir errores en el resumen, y si el empleado escribió datos sensibles, el resumen podría arrastrarlos a todos los turnos siguientes; habría que pasarlo por los mismos validadores. Con conversaciones de onboarding que suelen ser cortas, por ahora no compensa.
