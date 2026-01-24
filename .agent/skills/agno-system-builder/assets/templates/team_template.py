#!/usr/bin/env python3
"""
Template: Equipo Multi-Agente con AGNO
======================================

Este template crea un equipo de agentes especializados que colaboran
para completar tareas complejas.

Requisitos:
    pip install agno python-dotenv duckduckgo-search

Uso:
    1. Copia este archivo a tu proyecto
    2. Crea un archivo .env con tu API key
    3. Personaliza los agentes según tu caso de uso
    4. Ejecuta: python team_template.py

Variables de entorno requeridas:
    OPENROUTER_API_KEY  - API key de OpenRouter
"""

from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

# Cargar variables de entorno
load_dotenv()

# Configuración del modelo (compartido entre agentes)
MODEL_ID = "google/gemini-2.5-flash"


def create_researcher() -> Agent:
    """Crea el agente investigador."""
    return Agent(
        name="Investigador",
        role="Especialista en búsqueda y recopilación de información",
        model=OpenRouter(id=MODEL_ID),
        tools=[DuckDuckGoTools()],
        instructions=[
            "Busca información actualizada y relevante",
            "Verifica múltiples fuentes cuando sea posible",
            "Proporciona datos específicos y citables",
            "Indica la fecha de la información cuando sea relevante",
        ],
        show_tool_calls=True,
    )


def create_analyst() -> Agent:
    """Crea el agente analista."""
    return Agent(
        name="Analista",
        role="Especialista en análisis y síntesis de información",
        model=OpenRouter(id=MODEL_ID),
        instructions=[
            "Analiza la información recopilada críticamente",
            "Identifica patrones, tendencias y insights clave",
            "Evalúa la calidad y confiabilidad de los datos",
            "Extrae conclusiones basadas en evidencia",
        ],
    )


def create_writer() -> Agent:
    """Crea el agente redactor."""
    return Agent(
        name="Redactor",
        role="Especialista en comunicación y redacción",
        model=OpenRouter(id=MODEL_ID),
        instructions=[
            "Redacta contenido claro, estructurado y profesional",
            "Adapta el tono y estilo al público objetivo",
            "Organiza la información de forma lógica",
            "Incluye resúmenes ejecutivos cuando sea apropiado",
        ],
    )


def create_team() -> Team:
    """Crea y configura el equipo de agentes."""
    
    # Crear agentes especializados
    researcher = create_researcher()
    analyst = create_analyst()
    writer = create_writer()
    
    # Crear equipo coordinado
    team = Team(
        name="EquipoInvestigacion",
        
        # Modo de operación
        mode="coordinate",  # El líder coordina y delega tareas
        
        # Modelo del coordinador (puede ser más capaz)
        model=OpenRouter(id=MODEL_ID),
        
        # Miembros del equipo
        members=[researcher, analyst, writer],
        
        # Instrucciones del coordinador
        instructions=[
            "Coordina al equipo para completar la tarea solicitada",
            "Proceso recomendado:",
            "1. El Investigador busca y recopila información relevante",
            "2. El Analista procesa y extrae insights de los datos",
            "3. El Redactor produce el entregable final",
            "Asegura que cada paso se complete antes de pasar al siguiente",
            "Sintetiza las contribuciones en una respuesta coherente",
        ],
        
        # Opciones de visualización
        show_tool_calls=True,
        show_members_responses=True,  # Ver respuestas de cada miembro
        
        # Formato de salida
        markdown=True,
    )
    
    return team


def main():
    """Función principal - Demostración del equipo."""
    
    print("=" * 60)
    print("👥 Equipo Multi-Agente AGNO")
    print("=" * 60)
    print("Miembros: Investigador | Analista | Redactor")
    print("Modo: Coordinado")
    print("=" * 60)
    print()
    
    # Crear equipo
    team = create_team()
    
    # Ejemplos de tareas para el equipo
    tasks = [
        "Investiga las tendencias de IA generativa en 2025 y crea un resumen ejecutivo",
        "Analiza el estado actual del mercado de vehículos eléctricos y sus proyecciones",
        "Investiga las mejores prácticas en desarrollo de agentes de IA",
    ]
    
    print("📋 Tareas de ejemplo:")
    for i, task in enumerate(tasks, 1):
        print(f"   {i}. {task[:60]}...")
    print()
    
    # Modo interactivo
    while True:
        try:
            print("-" * 60)
            user_input = input("\n📝 Ingresa una tarea para el equipo (o 'salir'): ").strip()
            
            if user_input.lower() in ['salir', 'exit', 'quit', 'q']:
                print("\n👋 ¡Hasta luego!")
                break
            
            if not user_input:
                continue
            
            print("\n🔄 El equipo está trabajando en tu solicitud...\n")
            print("=" * 60)
            
            # Ejecutar tarea con el equipo
            team.print_response(user_input, stream=True)
            
            print("\n" + "=" * 60)
            print("✅ Tarea completada")
            
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Intenta de nuevo.\n")


if __name__ == "__main__":
    main()
