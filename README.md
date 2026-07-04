# 🤖 CrewAI vs LangGraph — Mismo caso, dos paradigmas

Implementación del mismo flujo de 3 agentes (investigador → redactor → revisor) en dos frameworks distintos, para comparar empíricamente sus tradeoffs — no desde el marketing, sino desde el código real.

**Caso de uso:** dado un tema técnico, el sistema investiga, redacta un informe estructurado y lo revisa críticamente para eliminar afirmaciones vagas o sin respaldo.

---

## ¿Por qué esta comparativa?

CrewAI y LangGraph son los dos frameworks dominantes para orquestación multi-agente en 2026. La mayoría de comparativas son teóricas. Esta implementa el mismo problema en ambos y documenta las diferencias reales de arquitectura, DX y soporte de protocolos.

---

## Implementaciones

### CrewAI — paradigma de equipo
```
crewai create crew → crew.jsonc + agents/*.jsonc
[Investigador] → context → [Redactor] → context → [Revisor]
   (ScrapeWebsiteTool)                              → report.md
```

Defines **quién es** cada agente (rol, objetivo, backstory) y **qué task** ejecuta. El framework maneja el paso de contexto entre agentes.

### LangGraph — paradigma de grafo de estados
```
State: {topic, research, draft, final_report, human_approved}
START → [investigar] → [redactar] → [solicitar_aprobacion]
                                           ↓ condicional
                                    sí → [revisar] → END
                                    no → [investigar] ← ciclo
```

Defines **cómo fluye el estado** (nodos, edges, condiciones). Control total y explícito, incluyendo ciclos y human-in-the-loop nativo.

---

## Comparativa empírica

| Criterio | CrewAI | LangGraph |
|---|---|---|
| **Setup inicial** | CLI interactiva, scaffolding automático | Archivo Python desde cero |
| **Paradigma** | Role-based (quién hace qué) | State-based (cómo fluye la información) |
| **Human-in-the-loop** | Manual por task | Nativo — el programa pausa y espera input real |
| **Ciclos/retry** | No nativo | Nativo con `add_conditional_edges` |
| **Interfaz de desarrollo** | ✅ TUI con progreso y tokens en tiempo real | ❌ Solo terminal — necesitas LangSmith |
| **Modificar comportamiento** | Editar JSONC | Editar Python — más cómodo para desarrolladores |
| **Trazabilidad** | Requiere CrewAI AMP (pago) | Checkpointer nativo gratuito + LangSmith |
| **Soporte MCP nativo** | ✅ `crewai-tools[mcp]` | ⚠️ Vía integración comunidad |
| **Costo por ejecución (Haiku 4.5)** | ~$0.13-0.16 | ~$0.03 (verificado con LangSmith) |

---

## Instalación y uso

### CrewAI
```bash
cd proyecto_crewai
pip install crewai
uv add "crewai[anthropic]"
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
crewai run
# Topic: "CrewAI framework for multi-agent orchestration"
```

### LangGraph
```bash
cd proyecto_langgraph
pip install langgraph langchain-anthropic python-dotenv
echo "ANTHROPIC_API_KEY=sk-ant-..." > .env
# Opcional: agregar variables de LangSmith para observabilidad
python agent.py
# Topic: "LangGraph framework for stateful agent orchestration"
```

### Observabilidad con LangSmith (LangGraph)
```python
import os
os.environ["LANGSMITH_API_KEY"] = "ls__..."
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "nombre-proyecto"
```
Agrega estas 3 líneas al inicio de `agent.py` — LangGraph las detecta automáticamente.

---

## Estructura del repo

```
proyecto_crewai/
├── agents/                    ← definición de agentes en JSONC
├── crew.jsonc                 ← configuración del crew y tasks
├── cliente_mcp.py             ← cliente que consume servidor MCP externo
└── pyproject.toml

proyecto_langgraph/
├── agent.py                   ← grafo completo con State, Nodes y Edges
└── report_langgraph.md        ← output de ejemplo
```

---

## Hallazgos empíricos

**CrewAI tiene mejor DX out-of-the-box**
El TUI nativo (progreso visual, tokens en tiempo real, activity log) hace que debuggear sea intuitivo sin configuración extra.

**LangGraph es más cómodo para modificar**
Paradójicamente, editar Python puro es más directo que navegar la CLI y el JSONC de CrewAI una vez que entiendes el patrón de grafos.

**El human-in-the-loop de LangGraph es cualitativamente diferente**
En CrewAI es un campo opcional en una task. En LangGraph, el programa pausa realmente — el checkpointer guarda el estado y puedes retomarlo horas después.

**El Revisor de LangGraph produjo output más riguroso**
Identificó contradicciones internas en el draft ("agnóstico pero acoplado con LangChain") que el Revisor de CrewAI no detectó. Posiblemente porque el State es más limpio sin ruido de logs.

**Problema de entorno Windows:**
- CrewAI: conflicto de venvs (externo vs `.venv` interno de uv), `crewai[anthropic]` como extra separado obligatorio
- LangGraph: ningún problema — pip install estándar, funciona limpio en Python 3.13

---

## Criterio de selección

**Usa CrewAI cuando:**
- Necesitas prototipado rápido
- El equipo incluye perfiles no técnicos
- Interoperabilidad MCP/A2A es prioridad desde el inicio
- El flujo es predominantemente secuencial

**Usa LangGraph cuando:**
- Necesitas ciclos, branching condicional o flujos no-lineales
- Human-in-the-loop es un requisito real de arquitectura
- Trazabilidad completa es requisito regulatorio (fintech, healthtech)
- El equipo es técnico y prefiere control total

---

## Conexión con el portafolio

- **Proyecto #3** — el `cliente_mcp.py` de CrewAI consume un [servidor MCP propio](https://github.com/KaisoDiego/mcp-polinizacion-cruzada) que expone herramientas de polinización cruzada

---

## Stack

- `crewai`, `crewai-tools` — orquestación multi-agente
- `langgraph`, `langchain-anthropic` — grafo de estados
- `anthropic` — SDK para llamadas al LLM (Claude Haiku 4.5)
- `langsmith` — observabilidad y trazabilidad (capa gratuita)
