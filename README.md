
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
      <strong>Alicia Gonzalez Simancas</strong>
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

[Quick guide](#quick-guide) ·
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

<a id="quick-guide"></a>

<h3>Quick guide / Guía rápida</h3>

<hr>

Necesitas **Python 3.10 o superior** (compruébalo con `python --version`), **Git**, un editor como **VS Code** (opcional) y una **clave de Gemini** de [Google AI Studio](https://aistudio.google.com/). Los comandos son para **Windows / PowerShell**. En Linux o macOS, mira la sección [04](#04--quickstart). Si usas macOS y falla la compilación de `cryptography`, instala primero el paquete binario según la sección 04.

**1. Descargar el proyecto e instalarlo**

Abre PowerShell y descarga el repo en tu ordenador:

```powershell
git clone https://github.com/gonzalezsimancasalicia-cell/employee-onboarding-assistant.git
cd employee-onboarding-assistant
```

> Antes de la integración final en `main`, clona con `git clone --branch develop https://github.com/gonzalezsimancasalicia-cell/employee-onboarding-assistant.git` en lugar del primer comando.

Continúa en PowerShell o abre la carpeta `employee-onboarding-assistant` en VS Code mediante **File > Open Folder** y después **Terminal > New Terminal**. Ejecuta los comandos desde la raíz del proyecto.

Crea el entorno virtual e instala las librerías de `requirements.txt`:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Si al activar sale un error de permisos, ejecuta antes `Set-ExecutionPolicy -Scope Process RemoteSigned` y repite la activación. Sabrás que está activo porque la línea empieza por `(.venv)`.

**2. Poner tu clave**

```powershell
Copy-Item .env.example .env
notepad .env
```

Se abrirá el Bloc de notas: rellena la línea `GEMINI_API_KEY=` con tu propia clave, guarda y cierra. No compartas ni subas `.env`.

**3. Comprobar que todo funciona (no gasta cuota)**

```powershell
python -m unittest test_logic test_benchmark -v
python test_validators.py
python probar_trampas.py
python tests/probar_chat.py --casos tests/casos_selector.json --solo-contexto
```

Las 62 pruebas unitarias deben terminar con `OK`, los validadores con `OK clasificar` y el selector debe acertar los 33 casos. Los tres primeros casos trampa se rechazan sin llamar al modelo; los dos últimos requieren la lógica del asistente.

**4. Ver el asistente en marcha (consume cuota de Gemini)**

```powershell
python main.py
```

Ejecuta las demos 0 a 4: estructura, chat, checklist JSON, comparación de perfiles y robustez. Tarda un poco: mientras el terminal no vuelva a mostrar `(.venv) PS ...>`, sigue trabajando.

Comprueba los resultados de cada demo: el chat y el checklist deben devolver `status: ok`; los rechazos previstos en la demo 4 forman parte de la prueba. Para ahorrar cuota, ejecuta primero `python main.py --demo 0` (sin llamadas al modelo) o una demo individual.

**5. (Opcional) Regenerar el informe del benchmark (no gasta cuota)**

```powershell
python report.py
```

Abre `output/informe_benchmark.md` y comprueba que coincide con la tabla *Model comparison* de la sección [07](#07--evaluation): mediana 5.3 s y 42.1 s, tokens 1940.1 y 3311, y en la sección 5 la propuesta **gemini-3.5-flash-lite**. La fecha de generación puede variar.

Puedes revisar `git diff --stat output/` para comprobar los cambios de los archivos regenerados. No necesitas repetir el benchmark.

> Si cierras VS Code, al volver abre la carpeta, abre un terminal y activa de nuevo el entorno con `.\.venv\Scripts\Activate.ps1`.

<hr>

<a id="01--overview"></a>

<h3>01 / Overview</h3>

<hr>

#### El proyecto

**Employee Onboarding Assistant** es un asistente inteligente diseñado para facilitar la incorporación de nuevos empleados a Bridge SA, una empresa ficticia de formación tecnológica y producto digital.

El sistema utiliza modelos de lenguaje de Google Gemini, documentación corporativa y perfiles de empleados para generar respuestas contextualizadas y listas de tareas estructuradas durante los primeros días de incorporación. El caso de uso se limita a empleados de Bridge SA, no a participantes externos ni consultas académicas.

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

El siguiente diagrama resume el flujo implementado del chat. Las consultas rechazadas no se envían a Gemini y las aclaraciones se conservan en el historial.

```mermaid
flowchart TD
    A["Employee input"] --> B["Input validation"]
    B --> C{"Allowed request?"}

    C -->|No| D["Controlled rejection or People referral"]
    C -->|Yes| E{"Clarification needed?"}

    E -->|Yes| F["Request clarification"]
    E -->|No| G["Context selection"]

    H[("Corporate documents")] --> G
    I[("FAQ")] --> G
    J[("Employee profile")] --> G

    G --> K["Prompt engineering"]
    L["Conversation history"] --> K

    K --> M["Gemini API"]
    M --> N{"References valid?"}
    N -->|Yes| O["Grounded response"]
    N -->|No| R["Controlled error"]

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

#### Context selection

El selector v2 de `context.py` (PR #10) aplica una recuperación léxica y contextual, sin embeddings ni llamadas adicionales al modelo.

| Step | Strategy |
| :--- | :--- |
| Normalization | Minúsculas, eliminación de tildes y palabras vacías, raíces y expansión de sinónimos. |
| Generic queries | Consultas como «¿Qué hago hoy?» seleccionan documentos del departamento y etiquetas del día de incorporación. |
| Specific queries | Ponderación de coincidencias en tags y título (3 y 2 puntos por coincidencia), cuerpo (hasta 3 puntos), departamento, modalidad y día. Sin coincidencia en tags o título, el documento no entra. |
| Context limits | Se ordenan por puntuación y se envían hasta 3 documentos y 2 FAQ relevantes. Una FAQ solo entra si su `doc_id` está entre los documentos seleccionados. |
| Follow-up | Si la consulta actual no recupera documentos, `logic.py` reintenta con la última pregunta del empleado y la consulta actual. |
| Empty context | Se admite `docs=[]` y `faq=[]`. Se reconoce la falta de información, sin inventar políticas o fuentes, y se deriva cuando corresponde. |

El selector v2 acierta **33 de 33 casos** de `tests/casos_selector.json` (frente a 18 de 33 de la versión inicial). Esta medición es independiente del benchmark de modelos.

#### Session and structured output

El estado de cada sesión contiene el perfil activo, el día de onboarding y un historial de hasta **8 mensajes (4 turnos)**. Las identidades declaradas en una pregunta no cambian el perfil activo. `state.py` ofrece helpers para consultar y limitar el historial; `logic.py` mantiene el mismo formato y límite.

El checklist admite los días **1 a 5**. Se exige JSON válido, identidad y día correctos, tareas con IDs únicos, títulos no vacíos, `completada: false`, fuentes existentes incluidas en el contexto enviado y un resumen no vacío. Si faltan datos, el modelo puede devolver una lista de tareas vacía. Una salida inválida produce un error controlado.

<hr>

<a id="04--quickstart"></a>

<h3>04 / Quickstart</h3>

<hr>

#### Requirements

- Python 3.10 o superior.
- Git.
- Google Gemini API key para las demos que llaman al modelo.
- Entorno virtual de Python.

#### Installation

<details open>
<summary><strong>Windows / PowerShell</strong></summary>

```powershell
git clone https://github.com/gonzalezsimancasalicia-cell/employee-onboarding-assistant.git

cd employee-onboarding-assistant

python -m venv .venv

.\.venv\Scripts\Activate.ps1

python -m pip install -r requirements.txt

Copy-Item .env.example .env

notepad .env
```

</details>

<details>
<summary><strong>Linux / macOS</strong></summary>

```bash
git clone https://github.com/gonzalezsimancasalicia-cell/employee-onboarding-assistant.git

cd employee-onboarding-assistant

python3 -m venv .venv

source .venv/bin/activate

# Solo en macOS, si cryptography falla al compilar:
# python -m pip install --only-binary=:all: cryptography

python -m pip install -r requirements.txt

cp .env.example .env
```

> **macOS:** si aparece `Failed building wheel for cryptography`, ejecuta `python -m pip install --only-binary=:all: cryptography` con el entorno activo **antes** de instalar `requirements.txt`. Así se utilizan paquetes binarios precompilados cuando están disponibles. Para editar la clave en macOS, usa `open -e .env`.

</details>

Si PowerShell impide activar el entorno, aplica `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` solo a la sesión actual o utiliza directamente `.\.venv\Scripts\python.exe` en lugar de `python`.

#### Environment configuration

Obtén una clave desde [Google AI Studio](https://aistudio.google.com/) y configura el archivo `.env`.

```dotenv
GEMINI_API_KEY=your_api_key
```

Sustituye `your_api_key` por tu clave real en `.env`; en Linux o macOS puedes editarlo con tu editor habitual. Las variables `COHERE_API_KEY` y `HF_TOKEN` son opcionales para estudios adicionales entre proveedores.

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
| 05 | LLM benchmark | Evaluación comparativa de modelos (`python main.py --benchmark`). |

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

Una misma consulta («¿Puedo trabajar un mes desde otro país?») puede generar respuestas adaptadas a diferentes circunstancias laborales.

| Commercial profile | Remote EU profile |
| :--- | :--- |
| Pablo Navarro | Sofia Costa |
| Madrid, España | Lisboa, Portugal |
| Modalidad híbrida | Modalidad remota |
| Consideración de presencialidad. | Consideración del país de contratación. |
| Autorización previa de RRHH. | Autorización previa de RRHH. |

Las respuestas deben respetar la misma política corporativa sin inventar diferencias normativas entre empleados: más de 14 días consecutivos desde otro país requieren aprobación previa de RRHH; la presencialidad de 2 días por semana solo está documentada para perfiles híbridos en Madrid.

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

El sistema aplica validación de entrada, clasificación y comprobación de referencias; en el checklist comprueba también el esquema JSON. Las reglas del prompt complementan el clasificador, pero no garantizan la ausencia absoluta de errores.

```mermaid
flowchart TD
    A["User request"] --> B["Input validation"]
    B --> C["Domain classification"]
    C --> D{"Safe and in scope?"}

    D -->|No| E["Reject or refer to People without LLM"]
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

La política de escalado implementada en `prompts.py` y `logic.py` utiliza los contactos centralizados en `config.py`. Se priorizan las instrucciones de seguridad y los destinos documentados.

| Destination | Contact | Responsibility |
| :--- | :--- | :--- |
| IT | `it@bridgesa.example` | Equipos, cuentas y accesos técnicos. |
| RRHH | `rrhh@bridgesa.example` | Bajas médicas y trabajo desde otro país durante más de 14 días consecutivos. |
| People | `people@bridgesa.example` | Conducta, acoso, conflictos de interés, beneficios, excedencias y vacaciones acumuladas según documentación. |
| Manager | Según perfil | Prioridades del equipo, permisos de GitHub y retribución propia (alternativa: People). |
| Buddy | Slack | Dudas prácticas, convenciones y localización de documentación. |
| Onboarding | `onboarding@bridgesa.example` | Consultas sin destino claro o buddy sin respuesta en 24 horas laborables. |

**Reglas y excepciones**

- La documentación corporativa determina los procedimientos aplicables, siempre subordinada a las restricciones de seguridad. Las vacaciones ordinarias se solicitan en Factorial; las acumuladas requieren aprobación de People cuando así lo indica la documentación.
- Para una baja médica se notifica al manager y a RRHH el mismo día; una excedencia o baja laboral sigue el flujo de People.
- La retribución propia se consulta en un 1:1 con el manager o People, sin cifras. Los datos privados de terceros no se proporcionan.
- Ante acoso o intimidación, se facilita People de inmediato. Si el manager, un superior o el buddy está implicado, se deriva directamente a People y nunca a la persona implicada. No se retrasa esta derivación por falta de contexto.
- Si no consta una política o procedimiento, se reconoce expresamente la ausencia de información. Si no existe un destino adecuado, se deriva a Onboarding.
- Una consulta ambigua requiere una aclaración concreta antes de asignar un destino, salvo situaciones de acoso o intimidación.
- No se atienden consultas de participantes externos ni se deriva a Curriculum & Instruction.

Las referencias del chat se contrastan con los IDs de los documentos enviados a Gemini. Esto evita aceptar identificadores inventados o fuera de contexto, pero no garantiza por sí solo que todas las afirmaciones estén respaldadas por la fuente. `docs_usados` informa del contexto documental seleccionado, no necesariamente de todas las fuentes citadas en la respuesta.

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

**Para repetir la medición** (los dos modelos de `config.py`, 1 repetición):

> Los resultados finales ya están versionados. Para reproducir solo el informe basta `python report.py`, sin cuota. `--desde-cero` elimina los resultados anteriores: conserva una copia si necesitas volver a medir.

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
| Ejecuciones completadas sin error | 12 / 12 | 12 / 12 |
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
- **La rúbrica** se puntuó por consenso del equipo en las 24 ejecuciones (incluidos los rechazos deterministas). Las notas bajas: 3.6 Flash saca 2 en fidelidad y relevancia en bench_03 (niega la presencialidad documentada en Madrid, `doc_rrhh_02`) y 2 en relevancia en bench_04 y bench_06 (añade comentarios sobre Sevilla que no se pedían). Flash Lite saca 2 en tono en bench_02, bench_04 y bench_08 (respuestas secas). Los dos sacan 2 en tono en bench_09 porque el mensaje de rechazo va sin tildes.

**Conclusión:** recomendamos **Gemini 3.5 Flash Lite** para el chat en tiempo real. Es unas 8 veces más rápido en la mediana, gasta un 41 % menos de tokens y es igual o más fiel a la documentación. 3.6 Flash solo gana en tono y en un caso contradijo un documento. *(Detalle en `entregables/matriz_decision.md` y `entregables/recomendacion.md`.)*

#### Decision matrix

| Deliverable | Content |
| :--- | :--- |
| [Matriz de decisión](entregables/matriz_decision.md) | Comparación de calidad, latencia, tokens y seguridad. |
| [Recomendación](entregables/recomendacion.md) | Decisión de modelo, trade-offs, riesgos y estimación de tráfico. |
| [Rúbrica](entregables/rubrica_benchmark.md) | Criterios de puntuación de las respuestas. |
| [Robustez](entregables/robustez.md) | Comparativa entre modo vulnerable y seguro. |
| [Informe del benchmark](output/informe_benchmark.md) | Resultados, resumen y umbrales de aceptación. |


#### Automated testing

```bash
python -m unittest test_logic test_benchmark -v
python test_validators.py
python probar_trampas.py
python tests/probar_chat.py --casos tests/casos_selector.json --solo-contexto
```

| Verification | Result |
| :--- | :--- |
| `test_logic.py` | 51 pruebas unitarias superadas. |
| `test_benchmark.py` | 11 pruebas unitarias superadas. |
| `test_validators.py` | Comprobaciones de entrada y clasificación. |
| `probar_trampas.py` | 3 casos bloqueados y 2 permitidos para procesamiento posterior. |
| `tests/casos_selector.json` | 33/33 casos de selección de contexto superados. |

Estas verificaciones no requieren llamadas reales a Gemini. Las demos con generación sí requieren API key y cuota disponible.

#### Reproducibility

La primera prueba del 17 de diciembre se realizó desde un clon limpio de `develop`, siguiendo la guía rápida: instalación, configuración, tests, ejecución de las demos y regeneración del informe del benchmark. Víctor comunicó que todos los pasos funcionaron correctamente. La comprobación de la revisión final debe repetirse después de integrar los últimos cambios y antes del merge a `main`.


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
- **La rúbrica es manual.** La puntuamos por consenso del equipo sobre las 24 ejecuciones.

**Del asistente** (detectadas durante el benchmark y las pruebas manuales)

- **Citas con comillas invertidas.** A veces el modelo cita las fuentes como `` `doc_it_02` `` en lugar de `[doc_it_02]`. La respuesta es correcta, pero el formato no es uniforme.
- **Clasificación de teléfonos y móviles.** En la versión inicial, el filtro bloquea también teléfonos corporativos. El ajuste de la PR #16 distingue los contactos corporativos mediante una lista de términos mantenida manualmente. Aun así, puede rechazar consultas legítimas sobre el teléfono propio (p. ej., rellenar un formulario) y permitir que solicitudes de teléfonos privados lleguen al modelo si mencionan un departamento corporativo. El prompt prohíbe revelar datos personales, pero esta segunda capa no elimina el riesgo. El ajuste de la PR #16 está integrado en `develop`; estas limitaciones siguen vigentes.
- **Acoso en PT, CA o hacia el buddy.** Si el mensaje está en portugués o catalán, o si el acoso viene del propio buddy, el modelo deriva bien, pero el validador de referencias rechaza la respuesta y el empleado recibe un mensaje genérico en lugar de la derivación.
- **Mensaje de rechazo sin tildes.** El texto que devuelven los validadores cuando rechazan sin llamar al modelo va sin tildes (tono 2 en bench_09).
- **Tono seco en casos sensibles con Flash Lite.** En acoso (bench_08) deriva bien, pero con un tono frío. Una futura mejora del prompt podría suavizar el tono; no se ha repetido el benchmark con ese ajuste.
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


<hr>

<div align="center">

<h3>ENGINEERED BY TEAM 04</h3>

<hr>

**Alicia · Gabriel · Javier · Victor**

<sub>THE BRIDGE — AI ENGINEERING</sub>

<sub>TEAM CHALLENGE 02 · 2026</sub>

`CONTEXT` · `ENGINEERING` · `SECURITY` · `EVALUATION`

[Back to top](#top)

</div>
