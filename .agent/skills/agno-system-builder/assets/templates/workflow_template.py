#!/usr/bin/env python3
"""
Template: Workflow Asíncrono con AGNO
=====================================

Este template implementa un workflow de múltiples etapas usando
agentes de forma asíncrona para máximo rendimiento.

Requisitos:
    pip install agno python-dotenv duckduckgo-search

Uso:
    1. Copia este archivo a tu proyecto
    2. Crea un archivo .env con tu API key
    3. Personaliza las etapas del workflow
    4. Ejecuta: python workflow_template.py

Variables de entorno requeridas:
    OPENROUTER_API_KEY  - API key de OpenRouter
"""

import asyncio
from datetime import datetime
from dataclasses import dataclass, field
from typing import Any
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.duckduckgo import DuckDuckGoTools

# Cargar variables de entorno
load_dotenv()

# Configuración
MODEL_ID = "google/gemini-2.5-flash"


@dataclass
class WorkflowState:
    """Estado compartido del workflow."""
    
    topic: str = ""
    research_data: str = ""
    analysis_result: str = ""
    draft_content: str = ""
    final_output: str = ""
    errors: list = field(default_factory=list)
    metadata: dict = field(default_factory=dict)
    
    def add_error(self, stage: str, error: str):
        """Registra un error en el workflow."""
        self.errors.append({
            "stage": stage,
            "error": error,
            "timestamp": datetime.now().isoformat()
        })


class ContentWorkflow:
    """
    Workflow para generación de contenido en múltiples etapas.
    
    Etapas:
    1. Investigación - Recopila información del tema
    2. Análisis - Procesa y extrae insights
    3. Borrador - Genera contenido inicial
    4. Revisión - Mejora y pule el contenido
    """
    
    def __init__(self):
        """Inicializa los agentes del workflow."""
        
        # Agente investigador
        self.researcher = Agent(
            name="Researcher",
            model=OpenRouter(id=MODEL_ID),
            tools=[DuckDuckGoTools()],
            instructions=[
                "Investiga el tema proporcionado exhaustivamente",
                "Recopila datos, estadísticas y hechos relevantes",
                "Busca múltiples fuentes para verificar información",
                "Organiza los hallazgos de forma estructurada",
            ],
        )
        
        # Agente analista
        self.analyst = Agent(
            name="Analyst",
            model=OpenRouter(id=MODEL_ID),
            instructions=[
                "Analiza la información de investigación",
                "Identifica los puntos más importantes",
                "Detecta patrones y tendencias",
                "Genera insights accionables",
            ],
        )
        
        # Agente redactor
        self.writer = Agent(
            name="Writer",
            model=OpenRouter(id=MODEL_ID),
            instructions=[
                "Crea contenido basado en la investigación y análisis",
                "Escribe de forma clara y atractiva",
                "Estructura el contenido lógicamente",
                "Incluye introducción, desarrollo y conclusión",
            ],
        )
        
        # Agente editor
        self.editor = Agent(
            name="Editor",
            model=OpenRouter(id=MODEL_ID),
            instructions=[
                "Revisa y mejora el contenido",
                "Corrige errores gramaticales y de estilo",
                "Mejora la claridad y fluidez",
                "Asegura coherencia y consistencia",
            ],
        )
    
    async def stage_research(self, state: WorkflowState) -> WorkflowState:
        """Etapa 1: Investigación."""
        
        print("📚 Etapa 1: Investigación")
        print("-" * 40)
        
        try:
            prompt = f"Investiga exhaustivamente el siguiente tema: {state.topic}"
            response = await self.researcher.arun(prompt)
            state.research_data = response.content
            print("✅ Investigación completada")
        except Exception as e:
            state.add_error("research", str(e))
            print(f"❌ Error en investigación: {e}")
        
        return state
    
    async def stage_analysis(self, state: WorkflowState) -> WorkflowState:
        """Etapa 2: Análisis."""
        
        print("\n🔍 Etapa 2: Análisis")
        print("-" * 40)
        
        if not state.research_data:
            state.add_error("analysis", "No hay datos de investigación")
            print("⚠️ Saltando análisis - sin datos de investigación")
            return state
        
        try:
            prompt = f"""
            Analiza la siguiente información de investigación y extrae los insights clave:
            
            {state.research_data}
            
            Proporciona:
            1. Puntos principales
            2. Tendencias identificadas
            3. Datos más relevantes
            4. Conclusiones preliminares
            """
            response = await self.analyst.arun(prompt)
            state.analysis_result = response.content
            print("✅ Análisis completado")
        except Exception as e:
            state.add_error("analysis", str(e))
            print(f"❌ Error en análisis: {e}")
        
        return state
    
    async def stage_draft(self, state: WorkflowState) -> WorkflowState:
        """Etapa 3: Creación de borrador."""
        
        print("\n✍️ Etapa 3: Redacción de borrador")
        print("-" * 40)
        
        if not state.analysis_result:
            # Usar datos de investigación si no hay análisis
            content_base = state.research_data or state.topic
        else:
            content_base = state.analysis_result
        
        try:
            prompt = f"""
            Escribe un artículo completo basado en la siguiente información:
            
            Tema: {state.topic}
            
            Contenido base:
            {content_base}
            
            El artículo debe incluir:
            - Título atractivo
            - Introducción que enganche al lector
            - Desarrollo con secciones claras
            - Conclusión con llamada a la acción
            """
            response = await self.writer.arun(prompt)
            state.draft_content = response.content
            print("✅ Borrador completado")
        except Exception as e:
            state.add_error("draft", str(e))
            print(f"❌ Error en redacción: {e}")
        
        return state
    
    async def stage_review(self, state: WorkflowState) -> WorkflowState:
        """Etapa 4: Revisión y edición."""
        
        print("\n📝 Etapa 4: Revisión y edición")
        print("-" * 40)
        
        if not state.draft_content:
            state.add_error("review", "No hay borrador para revisar")
            print("⚠️ Saltando revisión - sin borrador")
            return state
        
        try:
            prompt = f"""
            Revisa y mejora el siguiente artículo:
            
            {state.draft_content}
            
            Asegúrate de:
            1. Corregir cualquier error gramatical u ortográfico
            2. Mejorar la claridad y fluidez del texto
            3. Verificar la coherencia entre secciones
            4. Optimizar la estructura si es necesario
            
            Devuelve la versión final mejorada.
            """
            response = await self.editor.arun(prompt)
            state.final_output = response.content
            print("✅ Revisión completada")
        except Exception as e:
            state.add_error("review", str(e))
            print(f"❌ Error en revisión: {e}")
        
        return state
    
    async def run(self, topic: str) -> WorkflowState:
        """
        Ejecuta el workflow completo.
        
        Args:
            topic: Tema sobre el cual generar contenido
            
        Returns:
            Estado final del workflow con todos los resultados
        """
        
        print("=" * 60)
        print("🚀 Iniciando Workflow de Generación de Contenido")
        print("=" * 60)
        print(f"📌 Tema: {topic}")
        print(f"⏰ Inicio: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 60)
        
        # Inicializar estado
        state = WorkflowState(topic=topic)
        state.metadata["start_time"] = datetime.now().isoformat()
        
        # Ejecutar etapas secuencialmente
        state = await self.stage_research(state)
        state = await self.stage_analysis(state)
        state = await self.stage_draft(state)
        state = await self.stage_review(state)
        
        # Registrar fin
        state.metadata["end_time"] = datetime.now().isoformat()
        
        print("\n" + "=" * 60)
        if state.final_output:
            print("🎉 Workflow completado exitosamente!")
        else:
            print("⚠️ Workflow completado con errores")
        
        if state.errors:
            print(f"   Errores encontrados: {len(state.errors)}")
        
        print("=" * 60)
        
        return state


async def main():
    """Función principal - Demostración del workflow."""
    
    # Crear instancia del workflow
    workflow = ContentWorkflow()
    
    # Ejemplo de uso
    topic = "El impacto de la inteligencia artificial en el mercado laboral en 2025"
    
    # Ejecutar workflow
    result = await workflow.run(topic)
    
    # Mostrar resultado
    if result.final_output:
        print("\n" + "=" * 60)
        print("📄 RESULTADO FINAL")
        print("=" * 60)
        print(result.final_output)
    else:
        print("\n⚠️ No se generó output final")
        if result.errors:
            print("\n❌ Errores:")
            for error in result.errors:
                print(f"   - [{error['stage']}] {error['error']}")


if __name__ == "__main__":
    asyncio.run(main())
