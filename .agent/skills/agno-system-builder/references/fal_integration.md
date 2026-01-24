# Integración Multimedia con AGNO

> Guía completa para generación de imágenes (NanoBanana) y videos (Veo 3.1) con agentes AGNO.

## 🔑 Credenciales Configuradas

```bash
# NanoBanana - Imágenes (RECOMENDADO) ⭐
GOOGLE_API_KEY=AIzaSyAfZ8Z0plcUJ_AYat_CHASlQ5DzMaq0vl4

# Fal.ai - Videos (Veo 3.1) + Imágenes alternativas (FLUX)
FAL_KEY=1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1

# OpenRouter - LLMs (opcional para imágenes alternativas)
OPENROUTER_API_KEY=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
```

## 📊 Resumen de Opciones

| Contenido | Herramienta | Modelo | Recomendación |
|-----------|-------------|--------|---------------|
| **Imágenes** | NanoBananaTools (AGNO nativo) | `gemini-2.5-flash-image` | ⭐ **USAR ESTE** |
| Imágenes | Fal.ai FLUX | `fal-ai/flux/dev` | Alternativa |
| Imágenes | OpenRouter | `gemini-3-pro-image-preview` | Alternativa |
| **Videos** | Fal.ai Veo 3.1 | `fal-ai/veo3.1` | ⭐ **USAR ESTE** |

## 📦 Instalación

```bash
# Cliente Python de Fal.ai (para FLUX + Veo 3.1)
pip install fal-client

# Para NanoBanana (generación de imágenes nativa AGNO)
pip install google-genai Pillow

# Para OpenRouter/Gemini
pip install openai  # OpenRouter usa API compatible con OpenAI

# Para webhooks y verificación
pip install pynacl requests
```

---

## 🎬 GENERACIÓN DE VIDEO - Veo 3.1 vía Fal.ai (PREFERIDO)

### Overview

- **Endpoint**: `https://fal.run/fal-ai/veo3.1`
- **Model ID**: `fal-ai/veo3.1`
- **Category**: text-to-video
- **Provider**: Google (vía Fal.ai)
- **Feature único**: Generación de video CON AUDIO y DIÁLOGOS sincronizados

### Configuración Básica

```python
import fal_client
import os

os.environ["FAL_KEY"] = "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"

def on_queue_update(update):
    if isinstance(update, fal_client.InProgress):
        for log in update.logs:
           print(log["message"])

result = fal_client.subscribe(
    "fal-ai/veo3.1",
    arguments={
        "prompt": "A golden retriever running through a meadow at sunset, slow motion, cinematic",
        "aspect_ratio": "16:9",
        "duration": "8s",
        "resolution": "1080p",
        "generate_audio": True,
    },
    with_logs=True,
    on_queue_update=on_queue_update,
)

video_url = result["video"]["url"]
print(f"Video generado: {video_url}")
```

### Parámetros de Veo 3.1 (Input Schema)

| Parámetro | Tipo | Valores | Default | Descripción |
|-----------|------|---------|---------|-------------|
| `prompt` | string | - | *required* | Descripción del video (puede incluir diálogos) |
| `aspect_ratio` | enum | `"16:9"`, `"9:16"` | `"16:9"` | Relación de aspecto |
| `duration` | enum | `"4s"`, `"6s"`, `"8s"` | `"8s"` | Duración del video |
| `resolution` | enum | `"720p"`, `"1080p"` | `"720p"` | Resolución |
| `generate_audio` | bool | `true`, `false` | `true` | Generar audio (50% menos créditos si false) |
| `enhance_prompt` | bool | `true`, `false` | `true` | Mejorar prompt automáticamente |
| `negative_prompt` | string | - | - | Prompt negativo |
| `seed` | int | - | - | Semilla para reproducibilidad |
| `auto_fix` | bool | `true`, `false` | `true` | Corregir prompts que violan políticas |

### Output Schema

```json
{
  "video": {
    "url": "https://v3b.fal.media/files/b/kangaroo/oUCiZjQwEy6bIQdPUSLDF_output.mp4"
  }
}
```

### Ejemplo con Diálogo (Feature único de Veo 3.1)

Veo 3.1 puede generar videos con **diálogos sincronizados**:

```python
result = fal_client.subscribe(
    "fal-ai/veo3.1",
    arguments={
        "prompt": """Two person street interview in New York City.
Sample Dialogue:
Host: "Did you hear the news?"
Person: "Yes! The new AI model is amazing!"
        """,
        "aspect_ratio": "16:9",
        "duration": "8s",
        "generate_audio": True,  # Importante para diálogos
    },
)
```

### Integración con AGNO - Agente de Video Veo 3.1

```python
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.function import tool
import fal_client
import os

load_dotenv()

os.environ["FAL_KEY"] = "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"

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
    
    Args:
        prompt: Descripción detallada del video. Puede incluir diálogos con formato:
                "Sample Dialogue:
                 Person 1: 'texto'
                 Person 2: 'texto'"
        duration: Duración del video ("4s", "6s", "8s")
        aspect_ratio: Relación de aspecto ("16:9" horizontal, "9:16" vertical)
        resolution: Resolución ("720p", "1080p")
        generate_audio: Si True genera audio/diálogos, si False usa 50% menos créditos
    
    Returns:
        URL del video generado
    """
    try:
        def on_queue_update(update):
            if isinstance(update, fal_client.InProgress):
                for log in update.logs:
                    print(f"  📹 {log['message']}")
        
        print(f"🎬 Generando video con Veo 3.1...")
        print(f"   Prompt: {prompt[:100]}...")
        
        result = fal_client.subscribe(
            "fal-ai/veo3.1",
            arguments={
                "prompt": prompt,
                "duration": duration,
                "aspect_ratio": aspect_ratio,
                "resolution": resolution,
                "generate_audio": generate_audio,
                "enhance_prompt": True,
            },
            with_logs=True,
            on_queue_update=on_queue_update,
        )
        
        video_url = result["video"]["url"]
        return f"✅ Video generado exitosamente: {video_url}"
        
    except Exception as e:
        return f"❌ Error generando video: {str(e)}"


# Crear agente de video
video_agent = Agent(
    name="VideoCreator",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[generate_video_veo31],
    description="Agente experto en generación de videos con Veo 3.1 vía Fal.ai",
    instructions=[
        "Eres un experto en creación de videos con IA usando Veo 3.1",
        "Cuando el usuario pida un video, usa la herramienta generate_video_veo31",
        "Mejora los prompts del usuario para obtener mejores resultados:",
        "- Describe la escena con detalle (ambiente, iluminación, colores)",
        "- Especifica el movimiento de cámara (pan, zoom, tracking shot)",
        "- Indica el estilo visual (cinematográfico, documental, anime, etc)",
        "- Para videos con diálogo, usa el formato 'Sample Dialogue:' con los parlamentos",
        "- Sugiere duration='8s' para escenas complejas, '4s' para clips simples",
        "Informa al usuario sobre el progreso y proporciona la URL del video",
    ],
    markdown=True,
)

if __name__ == "__main__":
    video_agent.print_response(
        "Genera un video de un atardecer sobre el mar con olas suaves",
        stream=True,
    )
```

### Mejores Prácticas para Prompts de Video

```python
# ❌ Prompt pobre
"un gato"

# ✅ Prompt óptimo (escena cinematográfica)
"""
Cinematic shot of a fluffy orange cat sitting on a windowsill during golden hour.
The cat slowly turns its head toward the camera, eyes reflecting warm sunlight.
Shallow depth of field with bokeh background of a rainy city street.
Camera slowly pushes in. Soft, warm lighting. Film grain aesthetic.
"""

# ✅ Prompt con diálogo
"""
Coffee shop scene with two friends having a conversation.
Sample Dialogue:
Friend 1: "Have you tried the new AI tools?"
Friend 2: "Yes! They're incredible for creating content."
Warm lighting, cozy atmosphere, slight camera movement.
"""
```

### Uso con cURL

```bash
curl --request POST \
  --url https://fal.run/fal-ai/veo3.1 \
  --header "Authorization: Key $FAL_KEY" \
  --header "Content-Type: application/json" \
  --data '{
     "prompt": "Two person street interview in New York City.\nSample Dialogue:\nHost: \"Did you hear the news?\"\nPerson: \"Yes! This is amazing!\""
   }'
```

---

## 🖼️ GENERACIÓN DE IMÁGENES

### Opción 1: NanoBananaTools (AGNO Nativo) - RECOMENDADO ⭐

**NanoBananaTools** es la herramienta nativa de AGNO para generar imágenes usando Google's Gemini 2.5 Flash Image model (Nano Banana).

#### Instalación

```bash
pip install google-genai Pillow
```

#### Configuración

```bash
export GOOGLE_API_KEY=AIzaSyAfZ8Z0plcUJ_AYat_CHASlQ5DzMaq0vl4
```

#### Uso Básico

```python
from pathlib import Path
from agno.agent import Agent
from agno.tools.nano_banana import NanoBananaTools

# Agente básico con NanoBanana
agent = Agent(
    tools=[NanoBananaTools()], 
    name="NanoBanana Image Generator"
)

# Generar imagen
agent.print_response(
    "Generate an image of a futuristic city with flying cars",
    markdown=True,
)
```

#### Aspect Ratios Personalizados

```python
# Portrait (2:3)
portrait_agent = Agent(
    tools=[NanoBananaTools(aspect_ratio="2:3")],
    name="Portrait Generator",
)

# Widescreen (16:9)
widescreen_agent = Agent(
    tools=[NanoBananaTools(aspect_ratio="16:9")],
    name="Widescreen Generator",
)

# Panorámico (21:9)
panoramic_agent = Agent(
    tools=[NanoBananaTools(aspect_ratio="21:9")],
    name="Panoramic Generator",
)
```

#### Guardar Imagen Generada

```python
response = agent.run(
    "Create a panoramic nature scene with mountains and a lake at sunset",
    markdown=True,
)

# Guardar la imagen si está disponible
if response.images and response.images[0].content:
    output_path = Path("generated_image.png")
    with open(output_path, "wb") as f:
        f.write(response.images[0].content)
    print(f"Imagen guardada en: {output_path}")
```

#### Parámetros de NanoBananaTools

| Parámetro | Tipo | Default | Descripción |
|-----------|------|---------|-------------|
| `model` | `str` | `"gemini-2.5-flash-image"` | Modelo Nano Banana |
| `aspect_ratio` | `str` | `"1:1"` | Aspect ratio de la imagen |
| `api_key` | `str` | `None` | Google API key (o usar env var) |
| `enable_create_image` | `bool` | `True` | Habilitar generación |

**Aspect ratios soportados:** `1:1`, `2:3`, `3:2`, `3:4`, `4:3`, `4:5`, `5:4`, `9:16`, `16:9`, `21:9`

#### Integración con AGNO - Agente de Imágenes NanoBanana

```python
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.nano_banana import NanoBananaTools

# Agente de imágenes con NanoBanana
image_agent = Agent(
    name="ImageCreator",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[NanoBananaTools(aspect_ratio="16:9")],
    description="Agente experto en generación de imágenes con Nano Banana",
    instructions=[
        "Eres un experto en creación de imágenes con IA",
        "Usa NanoBanana para generar imágenes de alta calidad",
        "Mejora los prompts del usuario para obtener mejores resultados",
        "Describe detalladamente: sujeto, estilo, iluminación, composición",
    ],
    markdown=True,
)

if __name__ == "__main__":
    image_agent.print_response(
        "Genera una imagen de un atardecer sobre las montañas",
        stream=True,
    )
```

### Opción 2: Fal.ai FLUX (Alternativa)

```python
import fal_client
import os

os.environ["FAL_KEY"] = "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"

# FLUX.1 [dev] - Balance calidad/velocidad
result = fal_client.subscribe(
    "fal-ai/flux/dev",
    arguments={
        "prompt": "a face of a cute puppy, in the style of pixar animation",
        "image_size": "landscape_4_3",
        "num_images": 1,
        "seed": 6252023,
    },
)

image_url = result["images"][0]["url"]
print(f"Image URL: {image_url}")
```

### Opción 3: OpenRouter Gemini (Alternativa)

```python
from openai import OpenAI

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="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",
)

def generate_image_gemini(prompt: str) -> str:
    """
    Genera una imagen usando Gemini 3 Pro Image via OpenRouter.
    
    Model ID: google/gemini-3-pro-image-preview
    """
    response = client.chat.completions.create(
        model="google/gemini-3-pro-image-preview",
        messages=[
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": f"Generate an image: {prompt}"
                    }
                ]
            }
        ],
    )
    
    return response.choices[0].message.content
```

---

## 🔄 Fal.ai API - Referencia Completa

### Modelos de Imagen Disponibles

| Modelo | ID | Descripción | Uso |
|--------|-----|-------------|-----|
| FLUX.1 [dev] | `fal-ai/flux/dev` | Balance calidad/velocidad | General |
| FLUX.1 [schnell] | `fal-ai/flux/schnell` | Muy rápido (1-4 steps) | Prototipado |
| FLUX1.1 [pro] ultra | `fal-ai/flux-pro/v1.1-ultra` | Hasta 2K, fotorealismo | Profesional |
| Recraft V3 | `fal-ai/recraft-v3` | SOTA, texto, vectores | Logos, diseño |
| SD 3.5 Large | `fal-ai/stable-diffusion-v35-large` | Tipografía, prompts complejos | Arte |

### Modelos de Video Disponibles

| Modelo | ID | Descripción | Features |
|--------|-----|-------------|----------|
| **Veo 3.1** | `fal-ai/veo3.1` | Google, más avanzado | Audio, Diálogos |

### Sistema de Cola (Queue)

Para requests que toman más tiempo (como generación de video):

```python
# Método 1: subscribe (recomendado - espera automáticamente)
result = fal_client.subscribe(
    "fal-ai/veo3.1",
    arguments={"prompt": "..."},
    with_logs=True,
)

# Método 2: submit + get (control manual)
handler = fal_client.submit(
    "fal-ai/veo3.1",
    arguments={"prompt": "..."},
)

request_id = handler.request_id
print(f"Request ID: {request_id}")

# Verificar status
status = handler.status()
print(f"Status: {status}")

# Obtener resultado cuando esté listo
result = handler.get()
```

### Endpoints de Cola

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `https://queue.fal.run/{model_id}` | POST | Agregar request a la cola |
| `https://queue.fal.run/{model_id}/requests/{request_id}/status` | GET | Obtener status |
| `https://queue.fal.run/{model_id}/requests/{request_id}/status/stream` | GET | Stream de status |
| `https://queue.fal.run/{model_id}/requests/{request_id}` | GET | Obtener resultado |
| `https://queue.fal.run/{model_id}/requests/{request_id}/cancel` | PUT | Cancelar request |

### Status Types

- `IN_QUEUE`: En cola, con `queue_position`
- `IN_PROGRESS`: Procesando, con `logs`
- `COMPLETED`: Completado, resultado disponible

### Object Lifecycle

Controlar cuánto tiempo permanecen disponibles los archivos generados:

```python
# Via header
curl -X POST https://queue.fal.run/fal-ai/veo3.1 \
  -H "Authorization: Key $FAL_KEY" \
  -H 'X-Fal-Object-Lifecycle-Preference: {"expiration_duration_seconds": 3600}' \
  -d '{"prompt": "..."}'
```

---

## 🔔 Webhooks

Para procesos largos como generación de video:

```python
# Enviar request con webhook
curl --request POST \
  --url 'https://queue.fal.run/fal-ai/veo3.1?fal_webhook=https://tu-servidor.com/webhook' \
  --header "Authorization: Key $FAL_KEY" \
  --header 'Content-Type: application/json' \
  --data '{"prompt": "..."}'
```

### Respuesta del Webhook (Éxito)

```json
{
  "request_id": "123e4567-e89b-12d3-a456-426614174000",
  "gateway_request_id": "123e4567-e89b-12d3-a456-426614174000",
  "status": "OK",
  "payload": {
    "video": {
      "url": "https://v3b.fal.media/files/..."
    }
  }
}
```

### Verificación de Webhooks

```python
import base64
import hashlib
import time
import requests
from nacl.signing import VerifyKey
from nacl.encoding import HexEncoder
from nacl.exceptions import BadSignatureError

JWKS_URL = "https://rest.alpha.fal.ai/.well-known/jwks.json"

def verify_webhook(
    request_id: str,
    user_id: str,
    timestamp: str,
    signature_hex: str,
    body: bytes
) -> bool:
    """
    Verifica la firma de un webhook de Fal.ai.
    
    Headers requeridos:
    - X-Fal-Webhook-Request-Id
    - X-Fal-Webhook-User-Id
    - X-Fal-Webhook-Timestamp
    - X-Fal-Webhook-Signature
    """
    # Validar timestamp (±5 minutos)
    timestamp_int = int(timestamp)
    if abs(time.time() - timestamp_int) > 300:
        return False
    
    # Construir mensaje
    message = "\n".join([
        request_id,
        user_id,
        timestamp,
        hashlib.sha256(body).hexdigest()
    ]).encode("utf-8")
    
    # Obtener claves públicas
    jwks = requests.get(JWKS_URL, timeout=10).json().get("keys", [])
    signature_bytes = bytes.fromhex(signature_hex)
    
    # Verificar con cada clave
    for key in jwks:
        try:
            public_key = base64.urlsafe_b64decode(key.get("x"))
            verify_key = VerifyKey(public_key.hex(), encoder=HexEncoder)
            verify_key.verify(message, signature_bytes)
            return True
        except (BadSignatureError, Exception):
            continue
    
    return False
```

---

## 🤖 Integración Completa con AGNO

### Equipo Multi-Agente: Imagen (NanoBanana) + Video (Veo 3.1)

```python
from dotenv import load_dotenv
from agno.agent import Agent
from agno.team import Team
from agno.models.openrouter import OpenRouter
from agno.tools.function import tool
from agno.tools.nano_banana import NanoBananaTools
from agno.tools.fal import FalTools
import fal_client
import os

load_dotenv()

# Configurar API para Fal.ai (Veo 3.1)
os.environ["FAL_KEY"] = "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"

model = OpenRouter(id="google/gemini-2.5-flash")

# Tool para Veo 3.1
@tool
def generate_video_veo31(
    prompt: str,
    duration: str = "8s",
    aspect_ratio: str = "16:9",
    generate_audio: bool = True
) -> str:
    """
    Genera un video usando Veo 3.1 a través de Fal.ai.
    
    Args:
        prompt: Descripción detallada del video
        duration: "4s", "6s", "8s"
        aspect_ratio: "16:9" o "9:16"
        generate_audio: True para audio/diálogos
    
    Returns:
        URL del video generado
    """
    try:
        result = fal_client.subscribe(
            "fal-ai/veo3.1",
            arguments={
                "prompt": prompt,
                "duration": duration,
                "aspect_ratio": aspect_ratio,
                "generate_audio": generate_audio,
                "enhance_prompt": True,
            },
            with_logs=True,
        )
        return f"Video generado: {result['video']['url']}"
    except Exception as e:
        return f"Error: {str(e)}"


# Agente de imágenes con NanoBanana (RECOMENDADO)
image_creator = Agent(
    name="ImageCreator",
    role="Genera imágenes de alta calidad con NanoBanana",
    model=model,
    tools=[NanoBananaTools(aspect_ratio="16:9")],
    instructions=[
        "Usa NanoBanana (Gemini 2.5 Flash Image) para generar imágenes",
        "Crea prompts detallados y descriptivos",
        "Especifica estilo, iluminación, composición",
    ],
)

# Agente de video con Veo 3.1
video_creator = Agent(
    name="VideoCreator",
    role="Genera videos cinematográficos con Veo 3.1",
    model=model,
    tools=[generate_video_veo31],
    instructions=[
        "Usa Veo 3.1 vía Fal.ai para generar videos",
        "Describe movimiento de cámara y acción",
        "Para diálogos usa formato 'Sample Dialogue:'",
        "Especifica duración y aspect ratio apropiados",
    ],
)

# Agente director creativo
creative_director = Agent(
    name="CreativeDirector",
    role="Dirige y coordina la producción multimedia",
    model=model,
    instructions=[
        "Analiza el brief del usuario",
        "Decide si necesita imagen, video o ambos",
        "Coordina con los agentes especializados",
        "Asegura coherencia visual en el proyecto",
    ],
)

# Equipo de producción multimedia
media_team = Team(
    name="MediaProductionTeam",
    mode="coordinate",
    model=model,
    members=[creative_director, image_creator, video_creator],
    instructions=[
        "El Creative Director analiza el request",
        "Asigna tareas a Image o Video Creator según necesidad",
        "Puede usar ambos agentes para proyectos complejos",
        "Entrega resultados finales al usuario",
    ],
    show_members_responses=True,
    markdown=True,
)

if __name__ == "__main__":
    media_team.print_response(
        "Crea un thumbnail para YouTube sobre IA y un video corto de intro de 5 segundos",
        stream=True,
    )
```

### Agente Único con Todas las Capacidades

```python
from dotenv import load_dotenv
from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.function import tool
from agno.tools.nano_banana import NanoBananaTools
from agno.tools.fal import FalTools
import fal_client
import os

load_dotenv()

os.environ["FAL_KEY"] = "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"

@tool
def generate_video(
    prompt: str,
    duration: str = "8s",
    aspect_ratio: str = "16:9",
    generate_audio: bool = True
) -> str:
    """Genera video con Veo 3.1 vía Fal.ai. Usar para crear videos cinematográficos con audio."""
    try:
        result = fal_client.subscribe(
            "fal-ai/veo3.1",
            arguments={
                "prompt": prompt,
                "duration": duration,
                "aspect_ratio": aspect_ratio,
                "generate_audio": generate_audio,
            },
        )
        return f"Video creado: {result['video']['url']}"
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def generate_image_flux(prompt: str, model: str = "flux/dev") -> str:
    """Genera imagen con Fal.ai FLUX. Alternativa a NanoBanana."""
    try:
        result = fal_client.subscribe(
            f"fal-ai/{model}",
            arguments={"prompt": prompt, "num_images": 1}
        )
        return f"Imagen generada: {result['images'][0]['url']}"
    except Exception as e:
        return f"Error: {str(e)}"

# Agente multimedia completo
multimedia_agent = Agent(
    name="MultimediaCreator",
    model=OpenRouter(id="google/gemini-2.5-flash"),
    tools=[
        NanoBananaTools(aspect_ratio="16:9"),  # Imágenes (PREFERIDO)
        generate_image_flux,                    # Imágenes (Alternativa)
        generate_video,                         # Videos
        FalTools(),
    ],
    description="Agente experto en generación de contenido multimedia",
    instructions=[
        "Puedes generar tanto imágenes como videos según lo que pida el usuario",
        "Para IMÁGENES usa NanoBanana (create_image) - es la opción PREFERIDA",
        "Para IMÁGENES alternativa usa generate_image_flux",
        "Para VIDEOS usa generate_video (Veo 3.1 vía Fal.ai) - soporta DIÁLOGOS",
        "Veo 3.1 genera videos CON AUDIO automáticamente",
        "Siempre mejora los prompts del usuario para obtener mejores resultados",
    ],
    markdown=True,
)

if __name__ == "__main__":
    multimedia_agent.print_response(
        "Genera una imagen de portada para un podcast de tecnología",
        stream=True,
    )
```

---

## 📋 Cheatsheet Rápido

### Generar Imagen (NanoBanana - RECOMENDADO) ⭐

```python
from agno.agent import Agent
from agno.tools.nano_banana import NanoBananaTools

agent = Agent(tools=[NanoBananaTools(aspect_ratio="16:9")])
agent.print_response("Generate an image of a sunset over mountains")

# Guardar imagen
response = agent.run("Create a landscape")
if response.images and response.images[0].content:
    with open("image.png", "wb") as f:
        f.write(response.images[0].content)
```

### Generar Imagen (Fal.ai FLUX)

```python
import fal_client
os.environ["FAL_KEY"] = "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"

result = fal_client.subscribe("fal-ai/flux/dev", arguments={"prompt": "..."})
url = result["images"][0]["url"]
```

### Generar Imagen (Gemini 3 Pro via OpenRouter)

```python
from openai import OpenAI
client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key="sk-or-v1-..."
)
response = client.chat.completions.create(
    model="google/gemini-3-pro-image-preview",
    messages=[{"role": "user", "content": "Generate: ..."}]
)
```

### Generar Video (Veo 3.1 vía Fal.ai)

```python
import fal_client
os.environ["FAL_KEY"] = "1cd0e510-c208-4248-9076-c6d5e6be1a14:d6809264b5234bdf8bc77b4733a8d0b1"

result = fal_client.subscribe(
    "fal-ai/veo3.1",
    arguments={
        "prompt": "...",
        "duration": "8s",
        "aspect_ratio": "16:9",
        "generate_audio": True,
    }
)
url = result["video"]["url"]
```

---

## ⚠️ Solución de Problemas

### Error: FAL_KEY no encontrada

```python
import os
os.environ["FAL_KEY"] = "tu-key-aqui"
# O usar python-dotenv con archivo .env
```

### Error: Timeout en generación de video

```python
# Veo 3.1 puede tardar varios minutos
# El cliente subscribe espera automáticamente
# Para control manual usar submit + polling
```

### Error: Modelo no disponible

```python
# Verificar modelos disponibles en:
# - Fal.ai: https://fal.ai/models
# - OpenRouter: https://openrouter.ai/models
```

### Error: Rate Limit

```python
import time

# Implementar retry con backoff
for attempt in range(3):
    try:
        result = fal_client.subscribe(...)
        break
    except Exception as e:
        if "rate limit" in str(e).lower():
            time.sleep(2 ** attempt)
        else:
            raise
```

---

## 📚 Referencias

- [Fal.ai Model Playground](https://fal.ai/models)
- [Veo 3.1 API Docs](https://fal.ai/models/fal-ai/veo3.1/api)
- [Fal.ai Python Client](https://docs.fal.ai/clients/python)
- [OpenRouter Models](https://openrouter.ai/models)
