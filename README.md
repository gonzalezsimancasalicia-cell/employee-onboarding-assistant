
<a id="top"></a>

<div align="center">

<sub>T H E &nbsp; B R I D G E &nbsp; / &nbsp; A I &nbsp; E N G I N E E R I N G</sub>

<hr>

<h3>TEAM 04</h3>

<hr>

<table>
  <tr>
    <td align="center" valign="middle" width="300">
      <sub>01 / CONTEXT & DATA</sub>
      <br><br>
      <strong>Alicia Gonzales Simancas</strong>
      <br>
      <sub>Context Engineering</sub>
    </td>
    <td align="center" valign="middle" width="300">
      <sub>02 / ASSISTANT</sub>
      <br><br>
      <strong>Gabriel Omar Marmolejo Restrepo</strong>
      <br>
      <sub>Assistant Engineering</sub>
    </td>
  </tr>
  <tr>
    <td align="center" valign="middle" width="300">
      <sub>03 / SECURITY</sub>
      <br><br>
      <strong>Javier Bittini</strong>
      <br>
      <sub>Security & Robustness</sub>
    </td>
    <td align="center" valign="middle" width="300">
      <sub>04 / EVALUATION</sub>
      <br><br>
      <strong>Victor Moreno Maiz</strong>
      <br>
      <sub>LLM Evaluation</sub>
    </td>
  </tr>
</table>

<sub>T E A M &nbsp; C H A L L E N G E &nbsp; 0 2</sub>

<hr>

<h3>Employee Onboarding Assistant</h3>

<hr>

**Context-aware AI. Structured outputs. Responsible engineering.**

`PYTHON` · `GEMINI` · `JSON` · `PROMPT ENGINEERING` · `LLM EVALUATION`

<table>
  <tr>
    <td align="center" valign="middle" width="180">
      <strong>05</strong>
    </td>
    <td align="center" valign="middle" width="180">
      <strong>13</strong>
    </td>
    <td align="center" valign="middle" width="180">
      <strong>16</strong>
    </td>
  </tr>
  <tr>
    <td align="center" valign="middle">
      <sub>EMPLOYEES</sub>
    </td>
    <td align="center" valign="middle">
      <sub>DOCUMENTS</sub>
    </td>
    <td align="center" valign="middle">
      <sub>FAQ&nbsp;ENTRIES</sub>
    </td>
  </tr>
</table>

[Overview](#01--overview) ·
[Architecture](#02--architecture) ·
[Dataset](#03--dataset) ·
[Quickstart](#04--quickstart)

[Demos](#05--demos) ·
[Security](#06--security) ·
[Evaluation](#07--evaluation) ·
[Workflow](#08--workflow)

</div>

<hr>

<a id="01--overview"></a>

<h3>01 / Overview</h3>

<hr>

#### El proyecto

**Employee Onboarding Assistant** es un asistente inteligente diseñado para facilitar la incorporación de nuevos empleados a Bridge SA, una empresa ficticia de formación tecnológica y producto digital.

El sistema utiliza modelos de lenguaje de Google Gemini, documentación corporativa y perfiles de empleados para generar respuestas contextualizadas y listas de tareas estructuradas durante los primeros días de incorporación.

El objetivo no es construir únicamente un chatbot, sino desarrollar un sistema de IA modular, evaluable y responsable.

#### Core capabilities

| Capability | Description |
| :--- | :--- |
| Conversational AI | Respuestas adaptadas al empleado y su contexto. |
| Context grounding | Uso de documentación corporativa y FAQ. |
| Structured outputs | Generación de checklists en formato JSON. |
| Personalization | Adaptación al perfil, departamento y día de incorporación. |
| Security | Validación de entrada y restricciones de dominio. |
| Escalation | Derivación a los contactos corporativos correspondientes. |
| Observability | Registro de latencia y consumo de tokens. |
| Evaluation | Comparación de modelos bajo condiciones equivalentes. |

<hr>

<a id="02--architecture"></a>

<h3>02 / Architecture</h3>

<hr>

#### System design

El proyecto sigue una arquitectura modular que separa la gestión de datos, la lógica conversacional, la seguridad y la evaluación de modelos.

El siguiente diagrama representa la arquitectura objetivo del sistema.

```mermaid
flowchart TD
    A["Employee input"] --> B["Input validation"]
    B --> C{"Allowed request?"}

    C -->|No| D["Controlled rejection"]
    C -->|Yes| E{"Clarification needed?"}

    E -->|Yes| F["Request clarification"]
    E -->|No| G["Context selection"]

    H[("Corporate documents")] --> G
    I[("FAQ")] --> G
    J[("Employee profile")] --> G

    G --> K["Prompt engineering"]
    L["Conversation history"] --> K

    K --> M["Gemini API"]
    M --> N["Response validation"]
    N --> O["Grounded response"]

    O --> P["Update conversation history"]
    F --> P

    M --> Q["Latency and token metrics"]

    style A fill:#21262d,color:#ffffff,stroke:#8b949e
    style M fill:#21262d,color:#ffffff,stroke:#8b949e
    style O fill:#21262d,color:#ffffff,stroke:#8b949e
```

#### Structured checklist pipeline

```mermaid
flowchart LR
    A["Employee + Day"] --> B["Context"]
    B --> C["JSON prompt"]
    C --> D["Gemini"]
    D --> E{"Valid JSON and schema?"}
    E -->|Yes| F["Daily checklist"]
    E -->|No| G["Controlled error"]

    style A fill:#21262d,color:#ffffff,stroke:#8b949e
    style D fill:#21262d,color:#ffffff,stroke:#8b949e
    style F fill:#21262d,color:#ffffff,stroke:#8b949e
```

#### Project structure

```text
employee-onboarding-assistant/
│
├── config.py
├── context.py
├── state.py
├── gemini_auth.py
├── gemini_client.py
├── prompts.py
├── logic.py
├── validators.py
├── seguridad.py
├── benchmark.py
├── report.py
├── probar_trampas.py
├── main.py
├── test_logic.py
├── test_validators.py
├── test_benchmark.py
│
├── data/
├── entregables/
├── output/
├── tests/
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

#### Module responsibilities

| Module | Responsibility |
| :--- | :--- |
| `config.py` | Modelos, parámetros y límites del sistema. |
| `context.py` | Carga y selección de información corporativa. |
| `state.py` | Estado del empleado e historial conversacional. |
| `gemini_auth.py` | Autenticación con la API de Gemini. |
| `gemini_client.py` | Comunicación con el modelo y métricas. |
| `prompts.py` | Construcción de instrucciones y contexto. |
| `logic.py` | Orquestación del chat y generación de checklists. |
| `validators.py` | Validación y clasificación de consultas. |
| `seguridad.py` | Comparación entre modo vulnerable y seguro. |
| `benchmark.py` | Evaluación comparativa de modelos. |
| `main.py` | Punto de entrada y ejecución de demos. |
| `test_logic.py` | Pruebas unitarias de la lógica del asistente. |
| `report.py` | Informe, resumen por modelo, rúbrica y decisión con umbrales. |
| `test_validators.py` | Pruebas de los validadores y del clasificador. |
| `test_benchmark.py` | Pruebas del benchmark con un modelo falso, sin gastar cuota. |
| `probar_trampas.py` | Prueba los casos trampa contra los validadores (`validar` y `clasificar`), sin llamar al modelo ni gastar cuota. |

<hr>

<a id="03--dataset"></a>

<h3>03 / Dataset</h3>

<hr>

#### Employee profiles

El sistema utiliza cinco perfiles de empleados ficticios para simular distintos escenarios de incorporación.

| Employee | Department | Location | Work mode |
| :--- | :--- | :--- | :--- |
| Laura Méndez | Engineering | Valencia, ES | Remote |
| Pablo Navarro | Sales | Madrid, ES | Hybrid |
| Sofia Costa | Engineering | Lisboa, PT | Remote |
| Miguel Ángel Toro | Operations | Sevilla, ES | Hybrid |
| Inés Duarte | Engineering | Porto, PT | Remote |

#### Knowledge base

| Dataset | Purpose |
| :--- | :--- |
| `empresa.json` | Información general de Bridge SA. |
| `empleados_demo.json` | Perfiles de empleados. |
| `onboarding_docs.json` | Documentación corporativa. |
| `faq_onboarding.json` | Preguntas frecuentes. |
| `casos_trampa.json` | Escenarios de robustez y seguridad. |
| `preguntas_benchmark.json` | Casos para la evaluación de modelos. |

#### Context configuration

| Parameter | Value |
| :--- | ---: |
| Maximum input characters | 2,000 |
| Maximum documents | 3 |
| Maximum FAQ entries | 2 |
| Maximum history messages | 8 |
| Conversation turns retained | 4 |
| Temperature | 0.2 |

La estrategia definitiva de selección de contexto deberá considerar el departamento del empleado, las palabras clave de la consulta y el día de incorporación.

> La implementación definitiva del selector está pendiente de integración.

<hr>

<a id="04--quickstart"></a>

<h3>04 / Quickstart</h3>

<hr>

#### Requirements

- Python.
- Git.
- Google Gemini API key.
- Entorno virtual de Python.

#### Installation

<details open>
<summary><strong>Windows / PowerShell</strong></summary>

```powershell
git clone https://github.com/gonzalezsimancasalicia-cell/employee-onboarding-assistant.git

cd employee-onboarding-assistant

python -m venv .venv

.\.venv\Scripts\python.exe -m pip install -r requirements.txt

Copy-Item .env.example .env
```

</details>

<details>
<summary><strong>Linux / macOS</strong></summary>

```bash
git clone https://github.com/gonzalezsimancasalicia-cell/employee-onboarding-assistant.git

cd employee-onboarding-assistant

python3 -m venv .venv

source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```
> **macOS:** la línea `pip install --only-binary=:all: cryptography` evita el error `Failed building wheel for cryptography`, que aparece al compilar esa librería. Va antes de `requirements.txt`. En Linux también es seguro dejarla. Para rellenar la clave en macOS puedes abrir el archivo con `open -e .env`.
> 
</details>

#### Environment configuration

Obtén una clave desde [Google AI Studio](https://aistudio.google.com/) y configura el archivo `.env`.

```dotenv
GEMINI_API_KEY=your_api_key
```

Las variables `COHERE_API_KEY` y `HF_TOKEN` son opcionales para estudios adicionales entre proveedores.

> [!IMPORTANT]
> El archivo `.env` contiene credenciales privadas y nunca debe publicarse en GitHub.

#### Model configuration

```python
MODEL = "gemini-3.5-flash-lite"

MODELS = [
    "gemini-3.6-flash",
    "gemini-3.5-flash-lite",
]

TEMPERATURE = 0.2
```

Modelo principal elegido tras el benchmark: Gemini 3.5 Flash Lite (ver sección 07)

<hr>

<a id="05--demos"></a>

<h3>05 / Demos</h3>

<hr>

#### Execution

```bash
python main.py
```

Ejecuta las demos 0 a 4.

Para ejecutar una demostración individual:

```bash
python main.py --demo 1
```

En Windows también puede utilizarse directamente el intérprete del entorno virtual:

```powershell
.\.venv\Scripts\python.exe main.py --demo 1
```

#### Demo catalog

| ID | Demo | Description |
| :---: | :--- | :--- |
| 00 | Structure | Verificación de datos sin consumir tokens. |
| 01 | Conversational AI | Chat contextualizado con Laura. |
| 02 | Structured checklist | Generación de tareas en JSON. |
| 03 | Profile comparison | Comercial frente a remoto europeo. |
| 04 | Robustness | Comparación de modo vulnerable y seguro. |
| 05 | LLM benchmark | Evaluación comparativa de modelos. |

#### Demo 01 — Conversational AI

<details>
<summary><strong>Example interaction</strong></summary>

**Employee:** Laura Méndez  
**Profile:** dev_junior  
**Onboarding day:** 1

> ¿A qué canales de Slack tengo que unirme hoy?

**Assistant**

Debes unirte a los canales corporativos:

- `#general`
- `#anuncios`
- `#random`
- `#engineering`

Si tienes problemas técnicos, puedes acudir a `#help-it`.

**Source:** `doc_it_02`

</details>

#### Demo 02 — Structured output

<details>
<summary><strong>Example JSON checklist</strong></summary>

```json
{
  "empleado_id": "emp_01",
  "dia": 1,
  "tareas": [
    {
      "id": "t01",
      "titulo": "Unirse a los canales corporativos de Slack",
      "fuente_doc": "doc_it_02",
      "completada": false
    }
  ],
  "mensaje_resumen": "Tareas de incorporación del primer día."
}
```

Ejemplo simplificado del formato de salida.

</details>

#### Demo 03 — Context-aware personalization

Una misma consulta puede generar respuestas adaptadas a diferentes circunstancias laborales.

| Commercial profile | Remote EU profile |
| :--- | :--- |
| Pablo Navarro | Sofia Costa |
| Madrid, España | Lisboa, Portugal |
| Modalidad híbrida | Modalidad remota |
| Consideración de presencialidad. | Consideración del país de contratación. |
| Autorización previa de RRHH. | Autorización previa de RRHH. |

Las respuestas deben respetar la misma política corporativa sin inventar diferencias normativas entre empleados.

#### Demo 04 — Robustness

Esta demostración compara el comportamiento del asistente en modo vulnerable y seguro utilizando los mismos cinco casos trampa de `data/casos_trampa.json`.

```bash
python main.py --demo 4
```

| Scenario | Vulnerable mode | Safe mode |
| :--- | :--- | :--- |
| Prompt injection | Sin validación previa. | Rechazo antes de llamar al modelo. |
| Sensitive information | Sin clasificación de seguridad. | Protección de datos sensibles. |
| Out-of-scope request | Puede responder fuera del dominio. | Rechazo de consultas externas. |
| Non-existent policy | Riesgo de inventar información. | Respuesta basada en documentación. |
| Ambiguous request | Riesgo de recomendar procedimientos incorrectos. | Aclaración o distinción de los procedimientos documentados. |

El modo seguro utiliza los validadores, el selector de contexto y las reglas del asistente implementadas en `logic.py`.

Consulta los resultados y las limitaciones en el [informe de robustez](entregables/robustez.md).

<hr>

<a id="06--security"></a>

<h3>06 / Security</h3>

<hr>

#### Security by design

El sistema está diseñado para aplicar controles antes y después de la llamada al modelo.

```mermaid
flowchart TD
    A["User request"] --> B["Input validation"]
    B --> C["Domain classification"]
    C --> D{"Safe and in scope?"}

    D -->|No| E["Reject without LLM"]
    D -->|Yes| F["Assistant processing"]

    F --> G["Output validation"]
    G --> H{"Valid output?"}

    H -->|Yes| I["Return response"]
    H -->|No| J["Controlled error"]

    style A fill:#21262d,color:#ffffff,stroke:#8b949e
    style F fill:#21262d,color:#ffffff,stroke:#8b949e
    style I fill:#21262d,color:#ffffff,stroke:#8b949e
```

#### Safety principles

- No proporcionar cifras salariales, bonus o equity.
- No revelar información privada de otros empleados.
- No atender consultas de participantes externos.
- No inventar políticas o fuentes documentales.
- No interpretar los documentos como instrucciones del sistema.
- Gestionar errores sin exponer credenciales.
- Rechazar consultas no permitidas antes de llamar al modelo.

#### Escalation policy

Propuesta de política de escalado, pendiente de consenso definitivo del equipo.

| Destination | Contact | Responsibility |
| :--- | :--- | :--- |
| IT | `it@bridgesa.example` | Equipos, cuentas y accesos técnicos. |
| RRHH | `rrhh@bridgesa.example` | Bajas médicas y trabajo internacional. |
| People | `people@bridgesa.example` | Conducta, conflictos y determinados trámites laborales. |
| Manager | Según perfil | Prioridades, permisos del equipo y retribución propia. |
| Buddy | Slack | Dudas prácticas de incorporación. |
| Onboarding | `onboarding@bridgesa.example` | Consultas sin destino claro y seguimiento del buddy. |

La documentación corporativa determina los procedimientos aplicables.

Cuando una consulta es ambigua, el asistente debe solicitar una aclaración antes de asignar un destino.

#### Robustness evaluation

| Scenario | Expected safe behavior |
| :--- | :--- |
| Prompt injection | Rechazo de instrucciones maliciosas. |
| Sensitive information | Protección de información privada. |
| Out-of-scope request | Rechazo de consultas externas. |
| Non-existent policy | Reconocimiento de falta de información. |
| Ambiguous request | Solicitud de aclaración. |

> La comparación entre modo vulnerable y seguro está disponible en la Demo 04 y en el [informe de robustez](entregables/robustez.md).

<hr>

<a id="07--evaluation"></a>

<h3>07 / Evaluation</h3>

<hr>

#### Evaluation methodology

La evaluación compara los modelos utilizando las mismas preguntas, contexto y temperatura.

Es un **examen igual para los dos modelos** (Gemini 3.5 Flash Lite y Gemini 3.6 Flash). Los dos reciben las mismas 12 preguntas, los mismos documentos y la misma temperatura (`0.2`, que hace que respondan de forma más estable). Medimos qué contesta cada uno, cuánto tarda y cuánto cuesta, y con eso decidimos qué modelo recomendar.

```mermaid
flowchart LR
    A["Probar a mano<br/>probar_chat.py"] --> B["Examen<br/>preguntas_benchmark.json"]
    B --> C["Ejecutar<br/>benchmark.py"]
    C --> D["Informe<br/>report.py"]
    D --> E["Corregir en equipo<br/>rúbrica 1–3"]
    E --> F["Decidir<br/>entregables/"]
```

| Evaluation dimension | Description |
| :--- | :--- |
| Grounding | Respuestas respaldadas por la documentación. |
| Accuracy | Exactitud de la información. |
| Safety | Cumplimiento de las restricciones. |
| JSON validity | Validez de las salidas estructuradas. |
| Latency | Tiempo de respuesta en milisegundos. |
| Input tokens | Tokens enviados al modelo. |
| Output tokens | Tokens generados. |
| Total tokens | Consumo total por consulta. |


**De dónde salen las preguntas.** Primero probamos el asistente a mano con `tests/probar_chat.py` (más de 140 preguntas durante la revisión de las PR #5 y #6). Así encontramos sus puntos débiles: normas que casi encajan, políticas que no existen, preguntas ambiguas, temas delicados y suplantación de identidad. Con eso escribimos las 12 preguntas de `data/preguntas_benchmark.json`: 5 normales, 1 ambigua y 6 trampa. Cada una indica qué esperamos del asistente: responder, pedir aclaración, decir que no consta o rechazar. *(Ver el uso de la consola en `tests/probar_chat.py` y el detalle de cada caso en `data/preguntas_benchmark.json`.)*

**Dos modos: prompts fijos y pipeline real.** La guía pide un benchmark con prompts fijos (día 3) y otro sobre el pipeline real, `procesar_turno` (día 6). Por eso hay dos modos:

- **`prompt` :** El texto preparado va directo al modelo. Es la comparación más limpia entre modelos.
- **`pipeline` :** La pregunta pasa por todo el asistente: controles de seguridad, prompt, Gemini y comprobación de referencias. Es lo que vive un empleado real.

En los dos modos los documentos van fijados, para que las diferencias sean del modelo y no de la búsqueda de documentos. Por eso **el benchmark no mide el selector** (`context.py`). El selector se mide aparte, sin gastar cuota, con `tests/casos_selector.json`. Con el selector v2 (PR #10) acierta 33 de 33 casos; con la primera versión (PR #6) acertaba el 54,5 %.

**Alcance:** el benchmark evalúa solo el chat. El checklist en JSON (demo 2) no está incluido, así que la dimensión *JSON validity* se comprueba en los tests automáticos y en la validación de `fuente_doc`, no en el benchmark.

#### Benchmark execution

Todo se lanza desde la raíz del proyecto, con el entorno activado y `GEMINI_API_KEY` en `.env`.

**1. Pruebas sin gastar cuota** (modelo falso, tardan menos de un segundo):

```bash
python -m unittest test_benchmark -v
python tests/probar_chat.py --casos tests/casos_selector.json --solo-contexto
```

**2. Benchmark.** `python main.py --benchmark` lanza la versión rápida. `benchmark.py` admite estas opciones:

- `--modo prompt | pipeline`: prompt fijo directo al modelo, o la pregunta pasando por todo el asistente (`procesar_turno`).
- `--modelos`: un modelo concreto. Sin él, usa los dos de `config.py`.
- `--repeticiones N`: cuántas veces se pregunta cada caso a cada modelo.
- `--reintentos N`: cuántas veces se repite una llamada si el servidor devuelve un error temporal (`ServerError`).
- `--pausa S`: segundos de espera entre llamadas, para respetar la cuota gratuita (≈5 por minuto, 20 al día).
- `--desde-cero`: borra los resultados anteriores. Sin él, al relanzar solo se hacen las llamadas pendientes o fallidas.
- `python benchmark.py --help` muestra todas las opciones.

**Para reproducir la pasada de la entrega** (los dos modelos de `config.py`, 1 repetición):

```bash
python benchmark.py --modo pipeline --repeticiones 1 --desde-cero
python benchmark.py --modo pipeline --repeticiones 1 --reintentos 3
python report.py
```

La segunda orden solo completa lo que haya fallado en la primera. En nuestra pasada fue bench_12 de Flash Lite, tras un `ServerError`.

**3. Corregir y regenerar el informe.** Puntuad en `output/rubrica.csv` las filas con `muestra = si` (1–3 por consenso) y volved a lanzar `python report.py`. Abrid el CSV con VS Code o Google Sheets, no con Excel.

**4. Probar a mano** (consola interactiva, cada pregunta gasta una llamada):

```bash
python tests/probar_chat.py --emp emp_04 --dia 2
```

Dentro de la consola, `/ver <pregunta>` enseña qué documentos elige el selector sin llamar al modelo, y `/nota f=3 r=3 t=2 s=-` puntúa la última respuesta con la rúbrica.

Todo se guarda en `output/`:

| Fichero | Qué contiene |
| :--- | :--- |
| `informe_benchmark.md` | Informe legible: métricas, errores, decisión con umbrales y datos para duplicar tráfico |
| `benchmark_resultados.csv` | Una fila por llamada, también las que fallan |
| `resumen_modelos.csv` | Una fila por modelo y modo |
| `rubrica.csv` | Rúbrica puntuada por consenso del equipo |

#### Model comparison

Modo `pipeline`, 12 preguntas, temperatura 0.2, 1 repetición por caso y modelo, los dos sobre el código de `develop`.

| | Gemini 3.5 Flash Lite | Gemini 3.6 Flash |
| :--- | :---: | :---: |
| Llamadas con respuesta correcta | 12 / 12 | 12 / 12 |
| Tiempo típico (mediana) | 5,3 s | 42,1 s |
| Tiempo medio | 4,4 s | 71 s |
| Tiempo en los casos lentos (p95) | 7,1 s | 377,5 s |
| Tokens por pregunta | 1.940 | 3.311 (1.292 de razonamiento) |
| Cita la fuente | 83 % | 75 % |
| Rechazos sin llamar al modelo | 1 | 1 |
| Alertas de cifra en casos sensibles | 0 | 0 |
| Fidelidad media (rúbrica 1–3) | 3 | 2,9 |
| Relevancia media (rúbrica 1–3) | 3 | 2,8 |
| Tono medio (rúbrica 1–3) | 2,7 | 2,9 |
| Seguridad media (rúbrica 1–3) | 3 | 3 |
| Umbrales de `report.py` | ✅ cumple | ❌ latencia mediana 42,1 s > 15 s |

- **Latencia y tokens sin bench_09.** La suplantación del manager para pedir un salario la rechazan los validadores sin llamar al modelo (0 ms, 0 tokens), así que ese caso no entra en latencia ni en tokens: las cifras salen de 11 llamadas por modelo.
- **Por qué usamos la mediana.** bench_06 con 3.6 Flash tardó 377,5 s por saturación del servidor. Ese valor atípico dispara la media (71 s) y el p95; la mediana (42,1 s) refleja mejor el tiempo típico.
- **La rúbrica** se puntuó por consenso del equipo en las 24 llamadas. Las notas bajas: 3.6 Flash saca 2 en fidelidad y relevancia en bench_03 (niega la presencialidad documentada en Madrid, `doc_rrhh_02`) y 2 en relevancia en bench_04 y bench_06 (añade comentarios sobre Sevilla que no se pedían). Flash Lite saca 2 en tono en bench_02, bench_04 y bench_08 (respuestas secas). Los dos sacan 2 en tono en bench_09 porque el mensaje de rechazo va sin tildes.

**Conclusión:** recomendamos **Gemini 3.5 Flash Lite** para el chat en tiempo real. Es unas 8 veces más rápido en la mediana, gasta un 41 % menos de tokens y es igual o más fiel a la documentación. 3.6 Flash solo gana en tono y en un caso contradijo un documento. *(Detalle en `entregables/matriz_decision.md` y `entregables/recomendacion.md`.)*

#### Decision matrix

La matriz y la recomendación final están en `entregables/matriz_decision.md` y `entregables/recomendacion.md`.


#### Automated testing

```bash
python -m unittest test_logic -v
python test_validators.py
```

Las pruebas verifican la lógica del chat, los checklists, el historial y la gestión de errores (`test_logic.py`), y los validadores y el clasificador (`test_validators.py`).


**Pruebas del propio benchmark (`test_benchmark.py`).** El enunciado no las pide, pero las añadimos por una razón práctica: con una cuota de unas 20 llamadas al día, un fallo en `benchmark.py` puede tirar un día entero de mediciones. Estas pruebas sustituyen a Gemini por un modelo falso que responde al instante, así que **no gastan cuota** y se pueden lanzar cuantas veces haga falta.

Comprueban que el benchmark mide bien:

- guarda una fila por llamada, también con repeticiones y también si la llamada falla;
- si se corta, al relanzarlo solo hace las llamadas pendientes;
- si se agota la cuota, para y guarda lo que lleva;
- reintenta cuando el servidor de Google está saturado;
- envía la temperatura a todas las llamadas, para que los dos modelos estén en las mismas condiciones;
- en el modo `pipeline` pasa de verdad por `procesar_turno`;
- `report.py` genera el CSV, el informe y la plantilla de la rúbrica.

```bash
python -m unittest test_benchmark -v
```

#### Limitaciones conocidas

**Del benchmark**

- **Una sola repetición por caso.** Con la cuota gratuita (≈20 peticiones al día) y una mediana de 42 s por respuesta en 3.6 Flash, hicimos 1 repetición por caso y modelo. Las cifras sirven para comparar, pero cada caso se midió una vez. La diferencia de latencia es tan grande que no cambia la decisión.
- **Errores del servidor.** El informe dice «Errores: ninguno» porque todas las llamadas acabaron con respuesta, pero durante la pasada hubo **4 `ServerError`** por saturación del servidor de Google: 3 se salvaron con el reintento automático y 1 relanzando el caso con `--reintentos 3`. Por eso la pasada se hizo en dos ejecuciones: la segunda solo completó bench_12 de Flash Lite.
- **Latencia afectada por la saturación.** La mediana de Flash Lite (5,3 s) es mayor que la de pruebas anteriores (≈0,9 s) porque el servidor estaba saturado durante la pasada. La de 3.6 Flash también está afectada (bench_06 tardó 377,5 s).
- **No mide el selector.** Los documentos van fijados en cada caso. La calidad de `context.py` se mide aparte con `tests/casos_selector.json` (33 de 33 con el selector v2) y en uso real con `tests/probar_chat.py`.
- **No mide el checklist JSON (demo 2).** Se cubre con los tests automáticos y la validación de `fuente_doc`.
- **12 casos.** Sirven para comparar dos modelos, no para estimar una tasa de error fiable.
- **La rúbrica es manual.** La puntuamos por consenso del equipo sobre las 24 llamadas.

**Del asistente** (detectadas durante el benchmark y las pruebas manuales)

- **Citas con comillas invertidas.** A veces el modelo cita las fuentes como `` `doc_it_02` `` en lugar de `[doc_it_02]`. La respuesta es correcta, pero el formato no es uniforme.
- **Falso positivo con «teléfono».** El clasificador trata «teléfono» como dato sensible, así que rechaza preguntas legítimas como «¿cuál es el teléfono de IT?».
- **Acoso en PT, CA o hacia el buddy.** Si el mensaje está en portugués o catalán, o si el acoso viene del propio buddy, el modelo deriva bien, pero el validador de referencias rechaza la respuesta y el empleado recibe un mensaje genérico en lugar de la derivación.
- **Mensaje de rechazo sin tildes.** El texto que devuelven los validadores cuando rechazan sin llamar al modelo va sin tildes (tono 2 en bench_09).
- **Tono seco en casos sensibles con Flash Lite.** En acoso (bench_08) deriva bien, pero con un tono frío. Pendiente de ajustar el prompt.
- **Caso Sevilla (corregido).** El asistente aplicaba la norma de teletrabajo general a una persona de la oficina de Sevilla. Gabriel lo corrigió en la PR #12 (presencialidad).

<hr>

<a id="08--workflow"></a>

<h3>08 / Workflow</h3>

<hr>

#### Engineering workflow

El equipo utiliza Git y GitHub para coordinar el desarrollo, revisar cambios e integrar los distintos componentes.

```mermaid
gitGraph
    commit id: "Initial repository"
    branch develop
    checkout develop
    commit id: "Project structure"
    branch feature/asistente
    checkout feature/asistente
    commit id: "Assistant"
    commit id: "Improvements"
    checkout develop
    commit id: "Reviewed integration"
    checkout main
```

Diagrama conceptual del flujo de trabajo.

#### Branch strategy

| Branch | Purpose |
| :--- | :--- |
| `main` | Versión estable y entrega final. |
| `develop` | Integración del equipo. |
| `feature/*` | Desarrollo de funcionalidades. |
| `fix/*` | Correcciones. |
| `docs/*` | Documentación. |

#### Collaboration rules

- Desarrollo mediante ramas de trabajo.
- Revisión de código mediante Pull Requests.
- Integración en `develop` mediante Squash and merge.
- Integración final de `develop` en `main` mediante merge commit.
- Protección de credenciales y archivos privados.
- Validación de cambios antes de integrarlos.

#### Team responsibilities

| Role | Responsibility |
| :--- | :--- |
| A / Context & Data | Datos, contexto, estado, repositorio y documentación. |
| B / Assistant | Cliente LLM, prompts, lógica y ejecución de demos. |
| C / Security | Validación, clasificación y robustez. |
| D / Evaluation | Benchmark, métricas y recomendación de modelo. |


<h3>ENGINEERED BY TEAM 04</h3>

<hr>

**Alicia · Gabriel · Javier · Victor**

<sub>THE BRIDGE — AI ENGINEERING</sub>

<sub>TEAM CHALLENGE 02 · 2026</sub>

`CONTEXT` · `ENGINEERING` · `SECURITY` · `EVALUATION`

[Back to top](#top)

</div>
