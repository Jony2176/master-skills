#!/usr/bin/env python3
"""
Template: Agente Básico con AGNO
================================

Este template crea un agente conversacional simple.

Requisitos:
    pip install agno python-dotenv

Uso:
    1. Copia este archivo a tu proyecto
    2. Ejecuta: python basic_agent.py

Credenciales ya configuradas:
    OPENROUTER_API_KEY - Usando tu cuenta de OpenRouter
    Modelo: google/gemini-2.5-flash
"""

import os
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

# API Key de OpenRouter (ya configurada)
os.environ["OPENROUTER_API_KEY"] = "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"

# Modelo a usar
MODEL_ID = "google/gemini-2.5-flash"  # o "google/gemini-3-pro-preview"


def create_agent() -> Agent:
    """Crea y configura el agente básico."""
    
    agent = Agent(
        # Modelo: Usando tu cuenta de OpenRouter
        model=OpenRouter(id=MODEL_ID),
        
        # Identidad del agente
        name="AsistenteBasico",
        description="Soy un asistente de IA amigable y útil.",
        
        # Instrucciones de comportamiento
        instructions=[
            "Responde de forma clara, concisa y amigable",
            "Si no sabes algo, admítelo honestamente",
            "Usa ejemplos cuando ayuden a clarificar",
            "Mantén un tono profesional pero accesible",
        ],
        
        # Configuración de output
        markdown=True,  # Formatear respuestas en Markdown
    )
    
    return agent


def main():
    """Función principal - Loop de chat interactivo."""
    
    print("=" * 50)
    print("🤖 Agente AGNO - Modo Interactivo")
    print("=" * 50)
    print("Escribe 'salir' o 'exit' para terminar")
    print("=" * 50)
    print()
    
    # Crear agente
    agent = create_agent()
    
    # Loop de conversación
    while True:
        try:
            # Obtener input del usuario
            user_input = input("Tú: ").strip()
            
            # Verificar si quiere salir
            if user_input.lower() in ['salir', 'exit', 'quit', 'q']:
                print("\n👋 ¡Hasta luego!")
                break
            
            # Ignorar inputs vacíos
            if not user_input:
                continue
            
            # Obtener respuesta del agente
            print("\nAgente: ", end="", flush=True)
            agent.print_response(user_input, stream=True)
            print()  # Nueva línea después de la respuesta
            
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Intenta de nuevo o escribe 'salir' para terminar.\n")


if __name__ == "__main__":
    main()
