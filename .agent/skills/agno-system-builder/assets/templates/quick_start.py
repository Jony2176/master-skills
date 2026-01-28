#!/usr/bin/env python3
"""
🚀 AGNO Quick Start - Listo para Ejecutar
==========================================

Este script tiene TODO configurado. Solo ejecuta:
    python quick_start.py

Credenciales: OpenRouter (ya incluidas)
Modelo: google/gemini-2.5-flash
"""

import os

# ========================================
# CONFIGURACIÓN (YA LISTA - NO TOCAR)
# ========================================
os.environ["OPENROUTER_API_KEY"] = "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"
MODEL_ID = "google/gemini-2.5-flash"

# ========================================
# CÓDIGO DEL AGENTE
# ========================================
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

# Crear agente con búsqueda web
agent = Agent(
    name="AsistenteAGNO",
    model=OpenRouter(id=MODEL_ID),
    description="Asistente inteligente con capacidad de búsqueda web",
    tools=[DuckDuckGoTools()],
    instructions=[
        "Soy un asistente útil y amigable",
        "Puedo buscar información actualizada en internet",
        "Respondo de forma clara y concisa",
    ],
    show_tool_calls=True,
    markdown=True,
)

# ========================================
# LOOP DE CHAT
# ========================================
if __name__ == "__main__":
    print("=" * 50)
    print("🤖 AGNO Quick Start")
    print("=" * 50)
    print(f"Modelo: {MODEL_ID}")
    print("Capacidades: Chat + Búsqueda Web")
    print("Escribe 'salir' para terminar")
    print("=" * 50 + "\n")
    
    while True:
        try:
            user_input = input("Tú: ").strip()
            
            if user_input.lower() in ['salir', 'exit', 'quit', 'q']:
                print("\n👋 ¡Hasta luego!")
                break
            
            if not user_input:
                continue
            
            print("\nAgente: ", end="", flush=True)
            agent.print_response(user_input, stream=True)
            print("\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
