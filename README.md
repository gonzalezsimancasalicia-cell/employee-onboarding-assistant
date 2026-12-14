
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
├── main.py
├── test_logic.py
│
├── data/
├── entregables/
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

El modelo principal es provisional hasta completar la evaluación comparativa.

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

> La comparación definitiva entre modo vulnerable y seguro se completará después de integrar los validadores y las pruebas de robustez.

<hr>

<a id="07--evaluation"></a>

<h3>07 / Evaluation</h3>

<hr>

#### Evaluation methodology

La evaluación compara los modelos utilizando las mismas preguntas, contexto y temperatura.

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

#### Benchmark execution

```bash
python main.py --benchmark
```

#### Model comparison

| Metric | Gemini 3.5 Flash Lite | Gemini 3.6 Flash |
| :--- | :---: | :---: |
| Average latency | Pending | Pending |
| Average input tokens | Pending | Pending |
| Average output tokens | Pending | Pending |
| Response quality | Pending | Pending |
| Safety performance | Pending | Pending |

#### Decision matrix

La elección definitiva del modelo tendrá en cuenta la calidad de las respuestas, el coste, la latencia y la robustez.

Los resultados y la recomendación final se incorporarán en `entregables/`.

#### Automated testing

```bash
python -m unittest test_logic -v
```

Las pruebas verifican la lógica del chat, los checklists, el historial y la gestión de errores.

Las mejoras adicionales de escalado, ambigüedad y referencias documentales están disponibles en la [PR #5](https://github.com/gonzalezsimancasalicia-cell/employee-onboarding-assistant/pull/5), pendiente de integración.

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

<h3>Project status</h3>

<hr>

El proyecto se encuentra en fase de desarrollo e integración.

Las conclusiones definitivas se incorporarán después de completar las pruebas de seguridad, la selección de contexto y la evaluación comparativa de modelos.

Bridge SA y los empleados utilizados en las demostraciones son ficticios.

<div align="center">

<hr>

<h3>ENGINEERED BY TEAM 04</h3>

<hr>

**Alicia · Gabriel · Javier · Victor**

<sub>THE BRIDGE — AI ENGINEERING</sub>

<sub>TEAM CHALLENGE 02 · 2026</sub>

`CONTEXT` · `ENGINEERING` · `SECURITY` · `EVALUATION`

[Back to top](#top)

</div>
