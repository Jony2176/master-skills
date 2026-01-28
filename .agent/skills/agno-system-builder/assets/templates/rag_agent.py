#!/usr/bin/env python3
"""
Template: Agente con RAG (Knowledge Base) - AGNO
================================================

Este template crea un agente con acceso a una base de conocimiento
usando Retrieval-Augmented Generation (RAG).

Requisitos:
    pip install agno python-dotenv lancedb tantivy

Uso:
    1. Coloca tus documentos PDF en la carpeta docs/
    2. Ejecuta: python rag_agent.py --load  (primera vez)
    3. Ejecuta: python rag_agent.py  (consultas)

Variables de entorno requeridas:
    OPENROUTER_API_KEY  - API key de OpenRouter
    OPENAI_API_KEY      - Para embeddings (opcional si usas OpenRouter)
"""

import argparse
import os
from pathlib import Path
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.knowledge.pdf import PDFKnowledgeBase
from agno.knowledge.pdf_url import PDFURLKnowledgeBase
from agno.knowledge.text import TextKnowledgeBase
from agno.knowledge.combined import CombinedKnowledgeBase
from agno.vectordb.lancedb import LanceDb
from agno.embedder.openai import OpenAIEmbedder

# Cargar variables de entorno
load_dotenv()

# Configuración
MODEL_ID = os.getenv("MODEL_ID", "google/gemini-2.5-flash")
DOCS_DIR = Path("docs")
VECTOR_DB_PATH = Path("data/vectordb")


def create_knowledge_base() -> CombinedKnowledgeBase:
    """
    Crea la base de conocimiento combinada.
    
    Soporta:
    - PDFs locales (carpeta docs/)
    - PDFs desde URLs
    - Texto plano
    """
    
    # Configurar vector database
    vector_db = LanceDb(
        uri=str(VECTOR_DB_PATH),
        table_name="knowledge_base",
        # Usar embeddings de OpenAI (requiere OPENAI_API_KEY)
        # Si no tienes OpenAI, puedes usar alternativas como:
        # embedder=OllamaEmbedder(model="nomic-embed-text")
    )
    
    sources = []
    
    # Fuente 1: PDFs locales
    if DOCS_DIR.exists() and any(DOCS_DIR.glob("*.pdf")):
        pdf_kb = PDFKnowledgeBase(
            path=str(DOCS_DIR),
            vector_db=vector_db,
        )
        sources.append(pdf_kb)
        print(f"📁 PDFs locales: {len(list(DOCS_DIR.glob('*.pdf')))} archivos")
    
    # Fuente 2: PDFs desde URLs (ejemplo)
    # Descomenta y modifica según necesites
    """
    pdf_urls = [
        "https://ejemplo.com/documento1.pdf",
        "https://ejemplo.com/documento2.pdf",
    ]
    if pdf_urls:
        url_kb = PDFURLKnowledgeBase(
            urls=pdf_urls,
            vector_db=vector_db,
        )
        sources.append(url_kb)
        print(f"🌐 PDFs remotos: {len(pdf_urls)} URLs")
    """
    
    # Fuente 3: Texto adicional (FAQs, notas, etc.)
    additional_texts = [
        # Añade textos adicionales aquí
        # "Información importante: ...",
        # "FAQ: Pregunta frecuente 1 - Respuesta...",
    ]
    if additional_texts:
        text_kb = TextKnowledgeBase(
            texts=additional_texts,
            vector_db=vector_db,
        )
        sources.append(text_kb)
        print(f"📝 Textos adicionales: {len(additional_texts)}")
    
    if not sources:
        print("⚠️ No se encontraron fuentes de conocimiento")
        print(f"   Coloca archivos PDF en: {DOCS_DIR.absolute()}")
        return None
    
    # Combinar todas las fuentes
    knowledge = CombinedKnowledgeBase(sources=sources)
    
    return knowledge


def create_rag_agent(knowledge: CombinedKnowledgeBase) -> Agent:
    """Crea el agente con capacidades RAG."""
    
    agent = Agent(
        name="ExpertoDocumentos",
        model=OpenRouter(id=MODEL_ID),
        
        # Configuración de conocimiento
        knowledge=knowledge,
        search_knowledge=True,  # Buscar automáticamente en KB
        
        # Personalidad e instrucciones
        description="Soy un experto en los documentos de la base de conocimiento.",
        instructions=[
            "Siempre consulta la base de conocimiento antes de responder",
            "Basa tus respuestas en la información de los documentos",
            "Cita las fuentes cuando sea posible",
            "Si la información no está en los documentos, indícalo claramente",
            "No inventes información que no esté en la base de conocimiento",
        ],
        
        # Configuración de output
        markdown=True,
        show_tool_calls=True,  # Ver cuándo consulta la KB
    )
    
    return agent


def load_documents(knowledge: CombinedKnowledgeBase):
    """Carga los documentos en la base de conocimiento."""
    
    print("\n📚 Cargando documentos en la base de conocimiento...")
    print("   Esto puede tomar unos minutos dependiendo del tamaño.\n")
    
    try:
        knowledge.load(recreate=True)  # recreate=True para recargar todo
        print("\n✅ Documentos cargados exitosamente!")
        print(f"   Base de datos vectorial: {VECTOR_DB_PATH.absolute()}")
    except Exception as e:
        print(f"\n❌ Error al cargar documentos: {e}")
        raise


def interactive_chat(agent: Agent):
    """Loop de chat interactivo."""
    
    print("\n" + "=" * 60)
    print("🤖 Agente RAG - Consulta tus documentos")
    print("=" * 60)
    print("Escribe 'salir' para terminar")
    print("Escribe 'fuentes' para ver información de la KB")
    print("=" * 60 + "\n")
    
    while True:
        try:
            user_input = input("Tú: ").strip()
            
            if user_input.lower() in ['salir', 'exit', 'quit', 'q']:
                print("\n👋 ¡Hasta luego!")
                break
            
            if user_input.lower() == 'fuentes':
                print("\n📚 Fuentes de conocimiento:")
                print(f"   - Directorio de PDFs: {DOCS_DIR.absolute()}")
                print(f"   - Base vectorial: {VECTOR_DB_PATH.absolute()}")
                print()
                continue
            
            if not user_input:
                continue
            
            print("\n🔍 Consultando base de conocimiento...\n")
            print("Agente: ", end="", flush=True)
            agent.print_response(user_input, stream=True)
            print("\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 ¡Hasta luego!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


def main():
    parser = argparse.ArgumentParser(
        description="Agente RAG con base de conocimiento"
    )
    parser.add_argument(
        "--load", "-l",
        action="store_true",
        help="Cargar/recargar documentos en la base de conocimiento"
    )
    parser.add_argument(
        "--docs-dir", "-d",
        type=Path,
        default=DOCS_DIR,
        help=f"Directorio con documentos PDF (default: {DOCS_DIR})"
    )
    
    args = parser.parse_args()
    
    # Actualizar directorio de docs si se especificó
    global DOCS_DIR
    DOCS_DIR = args.docs_dir
    
    # Crear directorio de docs si no existe
    DOCS_DIR.mkdir(exist_ok=True)
    
    # Crear directorio de datos si no existe
    VECTOR_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    
    # Crear base de conocimiento
    print("🔧 Configurando base de conocimiento...")
    knowledge = create_knowledge_base()
    
    if knowledge is None:
        print("\n❌ No se pudo crear la base de conocimiento.")
        print(f"   Coloca archivos PDF en: {DOCS_DIR.absolute()}")
        return
    
    # Cargar documentos si se solicitó
    if args.load:
        load_documents(knowledge)
    
    # Verificar que la DB existe
    if not VECTOR_DB_PATH.exists():
        print("\n⚠️ La base de conocimiento no está inicializada.")
        print("   Ejecuta: python rag_agent.py --load")
        return
    
    # Crear agente
    print("🤖 Creando agente RAG...")
    agent = create_rag_agent(knowledge)
    
    # Iniciar chat
    interactive_chat(agent)


if __name__ == "__main__":
    main()
