from typing import TypedDict, Annotated
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langchain_anthropic import ChatAnthropic
from dotenv import load_dotenv
import operator
import os

load_dotenv()

# ── 1. STATE ──────────────────────────────────────────────────────────────────
# Todo lo que los nodos comparten y modifican
class State(TypedDict):
    topic: str                          # input inicial
    research: str                       # output del investigador
    draft: str                          # output del redactor
    final_report: str                   # output del revisor
    human_approved: bool                # punto de control humano
    messages: Annotated[list, operator.add]  # historial acumulativo

# ── 2. LLM ────────────────────────────────────────────────────────────────────
llm = ChatAnthropic(model="claude-haiku-4-5-20251001")

# ── 3. NODOS ──────────────────────────────────────────────────────────────────
def investigar(state: State) -> dict:
    """Nodo 1: Investigador"""
    print(f"\n🔍 INVESTIGANDO: {state['topic']}")
    response = llm.invoke(
        f"""Eres un investigador técnico especializado en frameworks de IA.
        Investiga en profundidad: {state['topic']}
        
        Produce un reporte estructurado con:
        - Descripción general
        - Características principales  
        - Ventajas y limitaciones
        - Casos de uso reales
        
        Mínimo 400 palabras, sin afirmaciones sin respaldo."""
    )
    return {"research": response.content}

def redactar(state: State) -> dict:
    """Nodo 2: Redactor"""
    print("\n✍️  REDACTANDO informe técnico...")
    response = llm.invoke(
        f"""Eres un redactor técnico. Transforma esta investigación en un informe 
        claro y accionable para un ingeniero de software.
        
        INVESTIGACIÓN:
        {state['research']}
        
        Formato: Markdown con introducción, secciones y conclusión accionable.
        Máximo 600 palabras."""
    )
    return {"draft": response.content}

def solicitar_aprobacion(state: State) -> dict:
    """Nodo 3: Human-in-the-loop — pausa para aprobación humana"""
    print("\n⏸️  BORRADOR LISTO — Revisión humana requerida")
    print("─" * 50)
    print(state['draft'])
    print("─" * 50)
    aprobacion = input("\n¿Aprobar este borrador para revisión final? (s/n): ")
    return {"human_approved": aprobacion.lower() == 's'}

def revisar(state: State) -> dict:
    """Nodo 4: Revisor de calidad"""
    print("\n🔎 REVISANDO calidad del informe...")
    response = llm.invoke(
        f"""Eres un revisor técnico crítico. Revisa este informe:
        
        {state['draft']}
        
        Identifica afirmaciones vagas, datos sin fuente o conclusiones no justificadas.
        Produce la versión final corregida con una sección ## Revisión al final
        que liste los cambios realizados y su justificación."""
    )
    return {"final_report": response.content}

# ── 4. EDGE CONDICIONAL ───────────────────────────────────────────────────────
def decidir_post_aprobacion(state: State) -> str:
    """Decide el siguiente nodo según la aprobación humana"""
    if state['human_approved']:
        return "revisar"
    else:
        # Si no aprueba, vuelve a investigar
        print("\n🔄 Borrador rechazado — reiniciando investigación")
        return "investigar"

# ── 5. GRAFO ──────────────────────────────────────────────────────────────────
checkpointer = MemorySaver()  # persiste state en memoria (SQLite en producción)

builder = StateGraph(State)

# Agregar nodos
builder.add_node("investigar", investigar)
builder.add_node("redactar", redactar)
builder.add_node("solicitar_aprobacion", solicitar_aprobacion)
builder.add_node("revisar", revisar)

# Agregar edges fijos
builder.add_edge(START, "investigar")
builder.add_edge("investigar", "redactar")
builder.add_edge("redactar", "solicitar_aprobacion")

# Edge condicional: según aprobación humana
builder.add_conditional_edges(
    "solicitar_aprobacion",
    decidir_post_aprobacion,
    {"revisar": "revisar", "investigar": "investigar"}
)

builder.add_edge("revisar", END)

# Compilar con checkpointer
graph = builder.compile(checkpointer=checkpointer)

# ── 6. EJECUCIÓN ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    topic = input("Tema a investigar: ")
    
    config = {"configurable": {"thread_id": "sesion-1"}}
    
    result = graph.invoke(
        {"topic": topic, "messages": [], "human_approved": False},
        config=config
    )
    
    print("\n" + "═" * 50)
    print("✅ INFORME FINAL")
    print("═" * 50)
    print(result['final_report'])
    
    # Guardar a disco
    with open("report_langgraph.md", "w", encoding="utf-8") as f:
        f.write(result['final_report'])
    print("\n📄 Guardado en report_langgraph.md")