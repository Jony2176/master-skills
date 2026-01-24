# Capacidades Multimodal

> Trabajar con imágenes, audio, video y archivos en AGNO

## Imágenes como Input

Usar imágenes como entrada para agentes.

### Ejemplo Básico

```python
from agno.agent import Agent
from agno.media import Image
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[DuckDuckGoTools()],
    markdown=True,
)

agent.print_response(
    "Tell me about this image and give me the latest news about it.",
    images=[
        Image(
            url="https://upload.wikimedia.org/wikipedia/commons/0/0c/GoldenGateBridge-001.jpg"
        )
    ],
    stream=True,
)
```

### Formas de Pasar Imágenes

```python
from agno.media import Image
from pathlib import Path

# Por URL
image_url = Image(url="https://example.com/image.jpg")

# Por filepath local
image_file = Image(filepath=Path("images/photo.jpg"))

# Por contenido en bytes
with open("image.png", "rb") as f:
    image_bytes = Image(content=f.read())

# Por base64
image_b64 = Image(content=base64_string, media_type="image/png")
```

### Analizar Imágenes

```python
from pathlib import Path
from agno.agent import Agent
from agno.media import Image
from agno.models.openai import OpenAIChat

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    id="image-to-text",
    name="Image to Text Agent",
    markdown=True,
    instructions=[
        "You are an AI agent that can generate text descriptions based on an image.",
    ],
)

image_path = Path("sample.jpg")
agent.print_response(
    "Write a 3 sentence fiction story about the image",
    images=[Image(filepath=image_path)],
    stream=True,
)
```

---

## Generación de Imágenes

### Con Model Native (Gemini)

```python
from io import BytesIO
from agno.agent import Agent, RunOutput
from agno.models.google import Gemini
from PIL import Image

agent = Agent(
    model=Gemini(
        id="gemini-2.0-flash-exp-image-generation",
        response_modalities=["Text", "Image"],
    )
)

run_response = agent.run("Make me an image of a cat in a tree.")

if run_response and run_response.images:
    for image_response in run_response.images:
        image_bytes = image_response.content
        if image_bytes:
            image = Image.open(BytesIO(image_bytes))
            image.show()
            # image.save("generated_image.png")
```

### Con DALL-E Tools

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.dalle import DalleTools

image_agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[DalleTools()],
    description="You are an AI agent that can create images using DALL-E.",
    instructions=[
        "When the user asks to create an image, use the DALL-E tool.",
        "Return the image URL in markdown: `![description](URL)`",
    ],
    markdown=True,
)

image_agent.print_response("Create an image of a sunset over mountains")
```

### Con OpenAI Tools (gpt-image-1)

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat
from agno.tools.openai import OpenAITools
from agno.utils.media import save_base64_data

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    db=SqliteDb(db_file="tmp/test.db"),
    tools=[OpenAITools(image_model="gpt-image-1")],
    add_history_to_context=True,
    markdown=True,
)

response = agent.run(
    "Generate a photorealistic image of a cozy coffee shop interior"
)

if response.images and response.images[0].content:
    save_base64_data(str(response.images[0].content), "tmp/coffee_shop.png")
```

### Image to Image

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.fal import FalTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[FalTools()],
    markdown=True,
    instructions=[
        "Use the `image_to_image` tool to generate the image.",
        "Return the image URL as provided, don't convert to markdown.",
    ],
)

agent.print_response(
    "a cat dressed as a wizard with a mystic forest background. "
    "Make it look like 'https://example.com/reference.png'"
)
```

---

## Audio

### Audio como Input

```python
from agno.agent import Agent
from agno.media import Audio
from agno.models.openai import OpenAIChat

agent = Agent(
    model=OpenAIChat(id="gpt-4o-audio-preview"),
    markdown=True,
)

agent.print_response(
    "What is being said in this audio?",
    audio=[Audio(url="https://example.com/audio.mp3")],
)
```

### Generar Audio (Text to Speech)

```python
from agno.agent import Agent, RunOutput
from agno.models.openai import OpenAIChat
from agno.utils.audio import write_audio_to_file

audio_agent = Agent(
    model=OpenAIChat(
        id="gpt-4o-mini-audio-preview",
        modalities=["text", "audio"],
        audio={"voice": "sage", "format": "wav"},
    ),
)

audio_response: RunOutput = audio_agent.run(
    "Narrate this story with flair: Once upon a time..."
)

if audio_response.response_audio is not None:
    write_audio_to_file(
        audio=audio_response.response_audio.content,
        filename="tmp/story.wav"
    )
```

### Image to Audio

Analizar imagen → crear historia → narrar:

```python
from pathlib import Path
from agno.agent import Agent, RunOutput
from agno.media import Image
from agno.models.openai import OpenAIChat
from agno.utils.audio import write_audio_to_file

# Agente de análisis de imagen
image_agent = Agent(model=OpenAIChat(id="gpt-4o-mini"))

image_story: RunOutput = image_agent.run(
    "Write a 3 sentence fiction story about the image",
    images=[Image(filepath=Path("sample.jpg"))],
)

# Agente de narración
audio_agent = Agent(
    model=OpenAIChat(
        id="gpt-4o-mini-audio-preview",
        modalities=["text", "audio"],
        audio={"voice": "sage", "format": "wav"},
    ),
)

audio_story: RunOutput = audio_agent.run(
    f"Narrate the story with flair: {image_story.content}"
)

if audio_story.response_audio is not None:
    write_audio_to_file(
        audio=audio_story.response_audio.content,
        filename="tmp/sample_story.wav"
    )
```

---

## Video

### Video como Input

```python
from agno.agent import Agent
from agno.media import Video
from agno.models.google import Gemini

agent = Agent(
    model=Gemini(id="gemini-2.0-flash"),
    markdown=True,
)

agent.print_response(
    "Summarize this video",
    videos=[Video(url="https://example.com/video.mp4")],
)
```

### Generar Video

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.replicate import ReplicateTools

video_agent = Agent(
    name="Video Generator Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[
        ReplicateTools(
            model="tencent/hunyuan-video:847dfa8b01e739637fc76f480ede0c1d76408e1d694b830b5dfb8e547bf98405"
        )
    ],
    instructions=[
        "When asked to create a video, use the `generate_media` tool.",
        "Return the URL as raw, don't convert to markdown.",
    ],
    markdown=True,
)

video_agent.print_response("Generate a video of a horse in the desert.")
```

### Video Caption Agent

```python
from agno.agent import Agent
from agno.models.openai import OpenAIChat
from agno.tools.moviepy_video import MoviePyVideoTools
from agno.tools.openai import OpenAITools

video_tools = MoviePyVideoTools(
    process_video=True,
    generate_captions=True,
    embed_captions=True
)

video_caption_agent = Agent(
    name="Video Caption Generator Agent",
    model=OpenAIChat(id="gpt-4o-mini"),
    tools=[video_tools, OpenAITools()],
    instructions=[
        "Process videos to generate captions:",
        "1. Extract audio from the video",
        "2. Transcribe the audio",
        "3. Generate SRT captions",
        "4. Embed captions into the video",
    ],
    markdown=True,
)

video_caption_agent.print_response(
    "Generate captions for {video_path} and embed them"
)
```

### Video to Shorts

```python
from agno.agent import Agent
from agno.media import Video
from agno.models.google import Gemini
from google.generativeai import upload_file

video_path = Path("sample.mp4")

agent = Agent(
    name="Video2Shorts",
    model=Gemini(id="gemini-2.0-flash-exp"),
    markdown=True,
    instructions=[
        "Analyze the video and identify engaging moments.",
        "Provide analysis in table format:",
        "Start Time | End Time | Description | Importance Score",
        "Focus on segments between 15-60 seconds long.",
    ],
)

# Upload video a Gemini
video_file = upload_file(video_path)

response = agent.run(
    "Analyze this video for short-form content",
    videos=[Video(url=video_file.uri)],
)
```

---

## Archivos

### Archivos como Input

```python
from agno.agent import Agent
from agno.media import File
from agno.models.anthropic import Claude

agent = Agent(
    model=Claude(id="claude-sonnet-4-0"),
    markdown=True,
)

agent.print_response(
    "Summarize the contents of the attached file.",
    files=[
        File(url="https://example.com/document.pdf"),
    ],
)
```

### File Generation Tools

Generar archivos en diferentes formatos:

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.models.openai import OpenAIChat
from agno.tools.file_generation import FileGenerationTools

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    db=SqliteDb(db_file="tmp/test.db"),
    tools=[FileGenerationTools(output_directory="tmp")],
    description="Assistant that can generate files in various formats.",
    instructions=[
        "When asked to create files, use file generation tools.",
        "Always provide meaningful content and appropriate filenames.",
    ],
    markdown=True,
)

response = agent.run(
    "Create a PDF report about renewable energy trends in 2024. "
    "Include sections on solar, wind, and hydroelectric power."
)

print(response.content)
if response.files:
    for file in response.files:
        print(f"Generated file: {file.filename} ({file.size} bytes)")
        if file.url:
            print(f"File location: {file.url}")
```

---

## Imágenes en Tools

Tools pueden recibir y procesar imágenes automáticamente:

```python
from typing import Optional, Sequence
from agno.agent import Agent
from agno.media import Image
from agno.models.openai import OpenAIChat
from agno.tools.dalle import DalleTools

def analyze_images(images: Optional[Sequence[Image]] = None) -> str:
    """Analyze all available images.
    
    Args:
        images: Images available to the tool (auto-injected)
    """
    if not images:
        return "No images available to analyze."
    
    analysis_results = []
    for i, image in enumerate(images):
        if image.url:
            analysis_results.append(f"Image {i + 1}: URL at {image.url}")
        elif image.content:
            analysis_results.append(f"Image {i + 1}: {len(image.content)} bytes")
    
    return f"Found {len(images)} images:\n" + "\n".join(analysis_results)

agent = Agent(
    model=OpenAIChat(id="gpt-4o"),
    tools=[DalleTools(), analyze_images],
    name="Joint Media Test Agent",
    add_history_to_context=True,
    send_media_to_model=False,  # No enviar media al modelo directamente
)

# Test: upload image y análisis
sample_image = Image(id="test_image_1", content=b"image_content")
response = agent.run(
    input="Count and analyze the available images.",
    images=[sample_image],
)
```

---

## Media en Historial

Las imágenes y media generadas persisten en el historial del agente:

```python
from agno.agent import Agent
from agno.db.sqlite import SqliteDb
from agno.tools.dalle import DalleTools

agent = Agent(
    tools=[DalleTools()],
    name="DALL-E Image Generator",
    add_history_to_context=True,  # Mantener media en historial
    db=SqliteDb(db_file="tmp/test.db"),
)

# Primera ejecución: genera imagen
agent.print_response(
    "Generate an image of a Siamese cat sitting on a couch?",
    markdown=True,
)

# Segunda ejecución: el agente recuerda la imagen anterior
agent.print_response(
    "Which type of animal and breed are we talking about?",
    markdown=True,
)
```

---

## Modelos con Soporte Multimodal

| Modelo | Images In | Images Out | Audio In | Audio Out | Video In | Files |
|--------|-----------|------------|----------|-----------|----------|-------|
| GPT-4o | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| GPT-4o-mini | ✅ | ❌ | ✅ | ✅ | ❌ | ✅ |
| Claude 3.5 Sonnet | ✅ | ❌ | ❌ | ❌ | ❌ | ✅ |
| Gemini 2.0 Flash | ✅ | ✅ | ✅ | ✅ | ✅ | ✅ |
| Gemini Pro | ✅ | ❌ | ✅ | ❌ | ✅ | ✅ |
