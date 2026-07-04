from pathlib import Path
import sys

from crewai import Agent, Task, Crew
from crewai_tools import MCPServerAdapter
from dotenv import load_dotenv
from mcp import StdioServerParameters

load_dotenv()

if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(__file__).resolve().parent.parent
MCP_PROJECT = ROOT / "proyecto_mcp_polinizacion"

def main():
    # Conectar al servidor MCP via stdio
    server_params = StdioServerParameters(
        command=str(MCP_PROJECT / "venv_mcp" / "Scripts" / "python.exe"),
        args=[str(MCP_PROJECT / "server.py")],
    )

    with MCPServerAdapter(server_params) as mcp_tools:
        print(f"Tools disponibles desde servidor MCP: {[t.name for t in mcp_tools]}")

        # Agente que usa las tools del servidor MCP
        agente = Agent(
            role="Arquitecto de Software con Polinización Cruzada",
            goal="Aplicar polinización cruzada para proponer implementaciones innovadoras",
            backstory="Eres un arquitecto que combina conocimiento de múltiples disciplinas para resolver problemas de software de formas no convencionales.",
            tools=list(mcp_tools),
            llm="anthropic/claude-haiku-4-5-20251001",
            verbose=True
        )

        tarea = Task(
            description="Aplica polinización cruzada al siguiente problema de software: diseñar un sistema de rate limiting para una API con alta concurrencia. Usa las herramientas disponibles en secuencia: primero abstrae_tool, luego compara_tool, finalmente implementa_tool.",
            expected_output="Documento completo con las 3 secciones: principios abstractos, correlación externa con nivel de confianza, y propuesta de implementación con pseudocódigo.",
            agent=agente
        )

        crew = Crew(agents=[agente], tasks=[tarea], verbose=True)
        resultado = crew.kickoff()

        print("\n" + "="*50)
        print("RESULTADO FINAL")
        print("="*50)
        print(resultado)

        # Guardar output
        with open("output_mcp_crewai.txt", "w", encoding="utf-8") as f:
            f.write(str(resultado))
        print("\nGuardado en output_mcp_crewai.txt")

if __name__ == "__main__":
    main()
