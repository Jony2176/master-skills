"""
Template: Agente Multimedia con Fal.ai (Videos Veo 3.1) + NanoBanana (Imágenes)

Este template implementa un agente AGNO capaz de generar tanto imágenes
como videos usando las mejores herramientas disponibles.

Características:
- Generación de imágenes con NanoBanana (gemini-2.5-flash-image) - NATIVO AGNO ⭐
- Generación de imágenes con FLUX (fal-ai/flux/dev) - Alternativa
- Generación de videos con Veo 3.1 (fal-ai/veo3.1) - SOPORTA DIÁLOGOS
- Misma API key de Fal.ai para FLUX y Veo 3.1

Requisitos:
    pip install agno fal-client google-genai Pillow python-dotenv

Configuración:
    Crear archivo .env con:
    FAL_KEY=1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1
    OPENROUTER_API_KEY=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
    GOOGLE_API_KEY=tu-api-key-de-google-ai-studio  # Para NanoBanana

Uso:
    python multimedia_agent.py
"""

from pathlib import Path
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.function import tool
from agno.tools.nano_banana import NanoBananaTools
from agno.tools.fal import FalTools
import fal_client
import os

load_dotenv()

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

# API Key para Fal.ai (FLUX + Veo 3.1)
os.environ["FAL_KEY"] = os.getenv(
    "FAL_KEY", 
    "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"
)

# Google API Key para NanoBanana
os.environ["GOOGLE_API_KEY"] = os.getenv(
    "GOOGLE_API_KEY",
    "AIzaSyAfZ8Z0plcUJ_AYat_CHASlQ5DzMaq0vl4"
)

# ============================================================================
# TOOLS DE GENERACIÓN
# ============================================================================

@tool
def generate_video_veo31(
    prompt: str,
    duration: str = "8s",
    aspect_ratio: str = "16:9",
    resolution: str = "1080p",
    generate_audio: bool = True
) -> str:
    """
    Genera un video usando Veo 3.1 a través de Fal.ai.
    Veo 3.1 es el modelo de video más avanzado de Google, con soporte para audio y diálogos.
    
    Args:
        prompt: Descripción detallada del video. Puede incluir diálogos con formato:
                "Sample Dialogue:
                 Person 1: 'texto'
                 Person 2: 'texto'"
        duration: Duración del video ("4s", "6s", "8s")
        aspect_ratio: Relación de aspecto ("16:9" horizontal, "9:16" vertical/TikTok)
        resolution: Resolución ("720p", "1080p")
        generate_audio: Si True genera audio/diálogos, si False usa 50% menos créditos
    
    Returns:
        URL del video generado o mensaje de error
    """
    try:
        def on_queue_update(update):
            if isinstance(update, fal_client.InProgress):
                for log in update.logs:
                    print(f"  📹 {log['message']}")
        
        print(f"🎬 Generando video con Veo 3.1 vía Fal.ai...")
        print(f"   Prompt: {prompt[:100]}...")
        print(f"   Duración: {duration} | Aspecto: {aspect_ratio} | Audio: {generate_audio}")
        
        result = fal_client.subscribe(
            "fal-ai/veo3.1",
            arguments={
                "prompt": prompt,
                "duration": duration,
                "aspect_ratio": aspect_ratio,
                "resolution": resolution,
                "generate_audio": generate_audio,
                "enhance_prompt": True,
                "auto_fix": True,
            },
            with_logs=True,
            on_queue_update=on_queue_update,
        )
        
        video_url = result["video"]["url"]
        return f"✅ Video generado exitosamente!\n🎥 URL: {video_url}"
        
    except Exception as e:
        return f"❌ Error generando video: {str(e)}"


@tool
def generate_image_flux(
    prompt: str,
    model: str = "flux/dev",
    image_size: str = "landscape_16_9",
    num_images: int = 1
) -> str:
    """
    Genera una imagen usando FLUX a través de Fal.ai.
    
    Args:
        prompt: Descripción detallada de la imagen a generar
        model: Modelo FLUX a usar:
               - "flux/dev" (recomendado, balance calidad/velocidad)
               - "flux/schnell" (muy rápido, 1-4 steps)
               - "flux-pro/v1.1-ultra" (máxima calidad, hasta 2K)
        image_size: Tamaño de la imagen:
                    - "square" (1:1)
                    - "portrait_4_3", "portrait_16_9"
                    - "landscape_4_3", "landscape_16_9"
        num_images: Número de imágenes a generar (1-4)
    
    Returns:
        URL(s) de la(s) imagen(es) generada(s) o mensaje de error
    """
    try:
        print(f"🖼️ Generando imagen con FLUX ({model})...")
        print(f"   Prompt: {prompt[:100]}...")
        
        result = fal_client.subscribe(
            f"fal-ai/{model}",
            arguments={
                "prompt": prompt,
                "image_size": image_size,
                "num_images": num_images,
            },
        )
        
        urls = [img["url"] for img in result["images"]]
        if len(urls) == 1:
            return f"✅ Imagen generada!\n🖼️ URL: {urls[0]}"
        else:
            urls_str = "\n".join([f"  {i+1}. {url}" for i, url in enumerate(urls)])
            return f"✅ {len(urls)} imágenes generadas!\n🖼️ URLs:\n{urls_str}"
        
    except Exception as e:
        return f"❌ Error generando imagen: {str(e)}"


# ============================================================================
# AGENTE MULTIMEDIA
# ============================================================================

# Configurar NanoBananaTools con aspect ratio por defecto
nano_banana = NanoBananaTools(aspect_ratio="16:9")

multimedia_agent = Agent(
    name="MultimediaCreator",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[generate_video_veo31, generate_image_flux, nano_banana, FalTools()],
    description="Agente experto en generación de contenido multimedia usando NanoBanana, Fal.ai FLUX y Veo 3.1",
    instructions=[
        "Eres un experto en creación de contenido multimedia con IA.",
        "",
        "## Capacidades:",
        "- **Imágenes (PREFERIDO)**: Usa `create_image` de NanoBananaTools (Gemini 2.5 Flash Image)",
        "- **Imágenes (Alternativa)**: Usa `generate_image_flux` para FLUX",
        "- **Videos**: Usa `generate_video_veo31` para crear videos cinematográficos CON AUDIO",
        "",
        "## Cuándo usar cada herramienta:",
        "- IMÁGENES con NanoBanana: thumbnails, posters, arte conceptual, fotos (RECOMENDADO)",
        "- IMÁGENES con FLUX: cuando se necesite estilo específico o mayor control",
        "- VIDEOS (generate_video_veo31): intros, clips, demostraciones, contenido dinámico, videos con diálogo",
        "",
        "## Para VIDEOS con Veo 3.1:",
        "- Veo 3.1 genera video CON AUDIO automáticamente",
        "- Para incluir diálogos, usa el formato:",
        "  'Sample Dialogue:",
        "   Person 1: \"Texto del diálogo\"",
        "   Person 2: \"Respuesta\"'",
        "- Usa aspect_ratio='9:16' para TikTok/Reels",
        "- Usa duration='4s' para clips cortos, '8s' para escenas complejas",
        "",
        "## Mejora los prompts del usuario:",
        "Para IMÁGENES incluye:",
        "- Sujeto principal y su posición",
        "- Estilo artístico (fotorealista, anime, ilustración, etc)",
        "- Iluminación (natural, dramática, suave, etc)",
        "- Composición y encuadre",
        "- Paleta de colores",
        "",
        "Para VIDEOS incluye:",
        "- Descripción de la escena inicial",
        "- Movimiento de cámara (pan, zoom, tracking, drone shot)",
        "- Acciones y movimientos de sujetos",
        "- Transiciones de iluminación",
        "- Estilo cinematográfico",
        "- Diálogos si aplica",
        "",
        "## Formato de respuesta:",
        "1. Confirma qué vas a crear (imagen o video)",
        "2. Muestra el prompt mejorado que usarás",
        "3. Genera el contenido",
        "4. Entrega el resultado con la URL o confirma que se guardó",
    ],
    markdown=True,
    show_tool_calls=True,
)


# ============================================================================
# EJECUCIÓN
# ============================================================================

if __name__ == "__main__":
    print("=" * 60)
    print("🎨 Agente Multimedia - NanoBanana + Fal.ai (FLUX + Veo 3.1)")
    print("=" * 60)
    print("\nCapacidades:")
    print("  📷 Imágenes: NanoBanana (gemini-2.5-flash-image) ⭐ PREFERIDO")
    print("  📷 Imágenes: FLUX (fal-ai/flux/dev) - Alternativa")
    print("  🎬 Videos:   Veo 3.1 (fal-ai/veo3.1) - CON AUDIO")
    print("\nEscribe 'salir' para terminar.\n")
    
    while True:
        user_input = input("📝 Tú: ").strip()
        
        if user_input.lower() in ["salir", "exit", "quit"]:
            print("\n👋 ¡Hasta luego!")
            break
        
        if not user_input:
            continue
        
        print()
        multimedia_agent.print_response(user_input, stream=True)
        print()
