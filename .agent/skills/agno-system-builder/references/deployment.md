# Guía de Deployment para Sistemas AGNO

Esta guía cubre todas las opciones de despliegue para sistemas de agentes AGNO.

---

## 🏠 Deployment Local (Desarrollo)

### Ejecución Directa

```bash
# Con Python directamente
python main.py

# Con uv (más rápido)
uv run python main.py
```

### Con AgentOS (Desarrollo)

```python
# main.py
from agno.os import AgentOS
from agno.agent import Agent
from agno.models.openrouter import OpenRouter

agent = Agent(
    name="MiAgente",
    model=OpenRouter(id="google/gemini-2.5-flash"),
)

agent_os = AgentOS(agents=[agent])
app = agent_os.get_app()

if __name__ == "__main__":
    agent_os.serve(
        app="main:app",
        reload=True,    # Hot reload para desarrollo
        port=7777,
        host="0.0.0.0"
    )
```

```bash
# Ejecutar
python main.py

# Acceder
# API: http://localhost:7777
# Docs: http://localhost:7777/docs
```

---

## 🐳 Deployment con Docker

### Dockerfile Básico

```dockerfile
# Dockerfile
FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código
COPY . .

# Variables de entorno
ENV PYTHONUNBUFFERED=1
ENV PORT=7777

# Exponer puerto
EXPOSE 7777

# Comando de inicio
CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "7777"]
```

### requirements.txt

```
agno>=1.0.0
python-dotenv>=1.0.0
openai>=1.0.0
duckduckgo-search>=4.0.0
lancedb>=0.4.0
uvicorn>=0.27.0
fastapi>=0.109.0
```

### docker-compose.yml

```yaml
version: '3.8'

services:
  agno-agent:
    build: .
    ports:
      - "7777:7777"
    environment:
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
      - ANTHROPIC_API_KEY=${ANTHROPIC_API_KEY}
    volumes:
      - ./data:/app/data  # Persistir memoria/vectordb
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:7777/health"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Opcional: Base de datos PostgreSQL
  postgres:
    image: postgres:16-alpine
    environment:
      - POSTGRES_USER=agno
      - POSTGRES_PASSWORD=agno_secret
      - POSTGRES_DB=agno_db
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

volumes:
  postgres_data:
```

### Comandos Docker

```bash
# Construir imagen
docker build -t agno-agent .

# Ejecutar contenedor
docker run -d \
  --name agno-agent \
  -p 7777:7777 \
  -e OPENROUTER_API_KEY=$OPENROUTER_API_KEY \
  -v $(pwd)/data:/app/data \
  agno-agent

# Con docker-compose
docker-compose up -d

# Ver logs
docker-compose logs -f agno-agent

# Detener
docker-compose down
```

---

## ☁️ Deployment en Cloud

### AWS (ECS/Fargate)

#### Task Definition

```json
{
  "family": "agno-agent-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::ACCOUNT:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "agno-agent",
      "image": "ACCOUNT.dkr.ecr.REGION.amazonaws.com/agno-agent:latest",
      "portMappings": [
        {
          "containerPort": 7777,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "PORT", "value": "7777"}
      ],
      "secrets": [
        {
          "name": "OPENROUTER_API_KEY",
          "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT:secret:agno/api-keys"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/agno-agent",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Run

```yaml
# service.yaml
apiVersion: serving.knative.dev/v1
kind: Service
metadata:
  name: agno-agent
spec:
  template:
    spec:
      containers:
        - image: gcr.io/PROJECT/agno-agent:latest
          ports:
            - containerPort: 7777
          env:
            - name: PORT
              value: "7777"
          envFrom:
            - secretRef:
                name: agno-secrets
          resources:
            limits:
              cpu: "1"
              memory: "1Gi"
```

```bash
# Deploy
gcloud run deploy agno-agent \
  --image gcr.io/PROJECT/agno-agent:latest \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-secrets=OPENROUTER_API_KEY=agno-api-key:latest
```

### Railway/Render/Fly.io

#### railway.json

```json
{
  "build": {
    "builder": "DOCKERFILE"
  },
  "deploy": {
    "startCommand": "python -m uvicorn main:app --host 0.0.0.0 --port $PORT",
    "healthcheckPath": "/health",
    "restartPolicyType": "ON_FAILURE"
  }
}
```

#### fly.toml

```toml
app = "agno-agent"
primary_region = "iad"

[build]
  dockerfile = "Dockerfile"

[env]
  PORT = "7777"

[http_service]
  internal_port = 7777
  force_https = true
  auto_stop_machines = true
  auto_start_machines = true
  min_machines_running = 0

[[vm]]
  cpu_kind = "shared"
  cpus = 1
  memory_mb = 1024
```

---

## 🔒 Seguridad en Producción

### Gestión de Secretos

```python
# Nunca hardcodear secretos
# ❌ MAL
api_key = "sk-or-v1-123..."

# ✅ BIEN - Variables de entorno
import os
api_key = os.getenv("OPENROUTER_API_KEY")

# ✅ MEJOR - Con validación
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openrouter_api_key: str
    openai_api_key: str | None = None
    debug: bool = False
    
    class Config:
        env_file = ".env"

settings = Settings()
```

### Rate Limiting

```python
from fastapi import FastAPI, Request
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# En AgentOS
from agno.os import AgentOS

agent_os = AgentOS(agents=[agent])
app = agent_os.get_app()

# Añadir rate limiting
app.state.limiter = limiter

@app.middleware("http")
async def rate_limit_middleware(request: Request, call_next):
    # Implementar lógica de rate limiting
    response = await call_next(request)
    return response
```

### CORS Configuración

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://midominio.com"],  # Específico, no "*"
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)
```

### Health Check Endpoint

```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "version": "1.0.0",
        "agents_loaded": len(agent_os.agents)
    }

@app.get("/ready")
async def readiness_check():
    # Verificar conexiones
    try:
        # Test de modelo
        test_response = agent.run("test", max_tokens=1)
        return {"status": "ready"}
    except Exception as e:
        return {"status": "not_ready", "error": str(e)}, 503
```

---

## 📊 Monitoreo y Observabilidad

### Logging Estructurado

```python
import logging
import json
from datetime import datetime

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_obj = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
        }
        if record.exc_info:
            log_obj["exception"] = self.formatException(record.exc_info)
        return json.dumps(log_obj)

# Configurar
logger = logging.getLogger("agno")
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
logger.setLevel(logging.INFO)
```

### Métricas con Prometheus

```python
from prometheus_client import Counter, Histogram, generate_latest
from fastapi import Response

# Métricas
REQUESTS_TOTAL = Counter(
    'agent_requests_total',
    'Total de requests al agente',
    ['agent_name', 'status']
)

REQUEST_DURATION = Histogram(
    'agent_request_duration_seconds',
    'Duración de requests',
    ['agent_name']
)

# Endpoint de métricas
@app.get("/metrics")
async def metrics():
    return Response(
        generate_latest(),
        media_type="text/plain"
    )

# Instrumentar agente
import time

async def instrumented_run(agent, message):
    start = time.time()
    try:
        response = await agent.arun(message)
        REQUESTS_TOTAL.labels(
            agent_name=agent.name,
            status="success"
        ).inc()
        return response
    except Exception as e:
        REQUESTS_TOTAL.labels(
            agent_name=agent.name,
            status="error"
        ).inc()
        raise
    finally:
        REQUEST_DURATION.labels(
            agent_name=agent.name
        ).observe(time.time() - start)
```

### Trazas con OpenTelemetry

```python
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter

# Configurar
provider = TracerProvider()
processor = BatchSpanProcessor(OTLPSpanExporter())
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

tracer = trace.get_tracer(__name__)

# Usar
async def traced_agent_call(agent, message):
    with tracer.start_as_current_span("agent_call") as span:
        span.set_attribute("agent.name", agent.name)
        span.set_attribute("message.length", len(message))
        
        response = await agent.arun(message)
        
        span.set_attribute("response.length", len(response.content))
        return response
```

---

## 🔄 CI/CD Pipeline

### GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy AGNO Agent

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.12'
      
      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-asyncio
      
      - name: Run tests
        run: pytest tests/ -v
        env:
          OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}

  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      
      - name: Build and push Docker image
        uses: docker/build-push-action@v5
        with:
          push: true
          tags: |
            ghcr.io/${{ github.repository }}:latest
            ghcr.io/${{ github.repository }}:${{ github.sha }}

  deploy:
    needs: build-and-push
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to Cloud Run
        uses: google-github-actions/deploy-cloudrun@v2
        with:
          service: agno-agent
          region: us-central1
          image: ghcr.io/${{ github.repository }}:${{ github.sha }}
```

---

## 📋 Checklist de Producción

### Pre-Deploy

- [ ] Variables de entorno configuradas en secrets manager
- [ ] `.env` no está en el repositorio (`.gitignore`)
- [ ] Dockerfile optimizado (multi-stage si es necesario)
- [ ] Health check endpoint implementado
- [ ] Rate limiting configurado
- [ ] CORS restringido a dominios permitidos
- [ ] Logging estructurado habilitado
- [ ] Tests pasando

### Post-Deploy

- [ ] Health check respondiendo
- [ ] Métricas llegando a dashboard
- [ ] Alertas configuradas
- [ ] Backups de datos configurados
- [ ] Documentación de API actualizada
- [ ] Runbook de incidentes creado

### Monitoreo Continuo

- [ ] Dashboard de métricas visible
- [ ] Alertas de errores activas
- [ ] Logs accesibles
- [ ] Costos de API monitoreados
- [ ] Performance dentro de SLOs

---

## 🆘 Troubleshooting Común

### Error: "Connection refused"

```bash
# Verificar que el servicio está corriendo
docker ps
curl http://localhost:7777/health

# Ver logs
docker logs agno-agent
```

### Error: "Rate limit exceeded"

```python
# Implementar backoff exponencial
agent = Agent(
    model=model,
    exponential_backoff=True,
    max_retries=3,
)
```

### Error: "Out of memory"

```bash
# Aumentar memoria del contenedor
docker run -m 2g agno-agent

# O en docker-compose
services:
  agno-agent:
    deploy:
      resources:
        limits:
          memory: 2G
```

### Error: "API key not found"

```bash
# Verificar variable de entorno
docker exec agno-agent env | grep API_KEY

# Verificar secrets en cloud
aws secretsmanager get-secret-value --secret-id agno/api-keys
```
