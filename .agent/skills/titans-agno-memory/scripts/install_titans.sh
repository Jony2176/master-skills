#!/bin/bash
#
# Titans + AGNO Installation Script
# ==================================
#
# Installs Titans Neural Memory API and AGNO dependencies on a new server.
#
# Requirements:
#   - Ubuntu 20.04+ or Debian 11+
#   - Python 3.10+
#   - 4GB RAM minimum
#   - Root or sudo access
#
# Usage:
#   bash install_titans.sh
#
# After installation:
#   1. Edit /opt/titans-agno/.env with your OpenRouter API key
#   2. Start the server: cd /opt/titans-agno && source .venv/bin/activate && python main.py
#

set -e

echo "=========================================="
echo "🧠 Titans + AGNO Installation"
echo "=========================================="

# Configuration
INSTALL_DIR="/opt/titans-agno"
TITANS_PORT=8888
PYTHON_VERSION="3.10"

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

log_info() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    log_warn "Not running as root. Some operations may fail."
fi

# Check Python version
log_info "Checking Python version..."
if command -v python3 &> /dev/null; then
    PYTHON_INSTALLED=$(python3 --version | cut -d' ' -f2 | cut -d'.' -f1,2)
    log_info "Python $PYTHON_INSTALLED found"
else
    log_error "Python 3 not found. Please install Python 3.10+"
    exit 1
fi

# Install system dependencies
log_info "Installing system dependencies..."
apt-get update -qq
apt-get install -y -qq python3-pip python3-venv git curl

# Create installation directory
log_info "Creating installation directory: $INSTALL_DIR"
mkdir -p "$INSTALL_DIR"
cd "$INSTALL_DIR"

# Create virtual environment
log_info "Creating Python virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

# Upgrade pip
log_info "Upgrading pip..."
pip install --upgrade pip -q

# Install dependencies
log_info "Installing Python packages..."
pip install -q \
    titans-pytorch \
    agno \
    openai \
    httpx \
    python-dotenv \
    fastapi \
    uvicorn \
    pydantic

# Create .env file
log_info "Creating environment file..."
cat > .env << 'EOF'
# Titans + AGNO Configuration
# ===========================

# OpenRouter API Key (required for AGNO agents)
# Get yours at: https://openrouter.ai/
OPENROUTER_API_KEY=sk-or-v1-YOUR-KEY-HERE

# LLM Model to use
MODEL_ID=google/gemini-2.5-flash

# Titans API port
TITANS_PORT=8888

# Memory configuration
MEMORY_DIM=128
CHUNK_SIZE=32
EOF

# Create main.py (Titans API server)
log_info "Creating Titans API server..."
cat > main.py << 'PYTHON'
#!/usr/bin/env python3
"""Titans Neural Memory API Server"""

import os
import torch
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
from dotenv import load_dotenv
from titans_pytorch import NeuralMemory

load_dotenv()

PORT = int(os.getenv("TITANS_PORT", "8888"))
MEMORY_DIM = int(os.getenv("MEMORY_DIM", "128"))
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", "32"))
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

app = FastAPI(title="Titans Memory API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

memory = NeuralMemory(dim=MEMORY_DIM, chunk_size=CHUNK_SIZE)
memory.to(DEVICE)
memory_texts: List[str] = []

def encode_text(text: str) -> torch.Tensor:
    indices = [ord(c) % 256 for c in text[:MEMORY_DIM]]
    indices += [0] * (MEMORY_DIM - len(indices))
    tensor = torch.tensor(indices, dtype=torch.float32)
    tensor = (tensor / 128.0) - 1.0
    return tensor.unsqueeze(0).unsqueeze(0).to(DEVICE)

class StoreRequest(BaseModel):
    text: str

class RetrieveRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

@app.get("/health")
def health():
    return {"status": "ok", "items": len(memory_texts), "device": DEVICE, "memory_dim": MEMORY_DIM, "chunk_size": CHUNK_SIZE}

@app.post("/store")
def store(req: StoreRequest):
    if not req.text.strip():
        raise HTTPException(400, "Text cannot be empty")
    encoded = encode_text(req.text)
    seq = encoded.expand(-1, CHUNK_SIZE, -1)
    with torch.no_grad():
        _ = memory(seq)
    memory_texts.append(req.text)
    return {"status": "stored", "items": len(memory_texts)}

@app.post("/retrieve")
def retrieve(req: RetrieveRequest):
    query_lower = req.query.lower()
    results = [t for t in memory_texts if query_lower in t.lower()][:req.top_k]
    return {"query": req.query, "results": results}

@app.get("/memory")
def list_memory():
    return {"count": len(memory_texts), "items": memory_texts.copy()}

@app.delete("/memory")
def clear_memory():
    global memory, memory_texts
    count = len(memory_texts)
    memory_texts.clear()
    memory = NeuralMemory(dim=MEMORY_DIM, chunk_size=CHUNK_SIZE)
    memory.to(DEVICE)
    return {"status": "cleared", "items_removed": count}

if __name__ == "__main__":
    print(f"🧠 Titans API starting on port {PORT}")
    print(f"📚 Docs: http://0.0.0.0:{PORT}/docs")
    print(f"🔧 Device: {DEVICE}")
    uvicorn.run(app, host="0.0.0.0", port=PORT)
PYTHON

# Create systemd service
log_info "Creating systemd service..."
cat > /etc/systemd/system/titans-api.service << EOF
[Unit]
Description=Titans Neural Memory API
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=$INSTALL_DIR
Environment=PATH=$INSTALL_DIR/.venv/bin
ExecStart=$INSTALL_DIR/.venv/bin/python main.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# Reload systemd
systemctl daemon-reload

# Test installation
log_info "Testing Titans installation..."
python -c "from titans_pytorch import NeuralMemory; print('✅ Titans imported successfully')"

echo ""
echo "=========================================="
echo "✅ Installation Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo ""
echo "1. Edit your API key:"
echo "   nano $INSTALL_DIR/.env"
echo ""
echo "2. Start the server manually:"
echo "   cd $INSTALL_DIR && source .venv/bin/activate && python main.py"
echo ""
echo "   Or use systemd:"
echo "   systemctl start titans-api"
echo "   systemctl enable titans-api"
echo ""
echo "3. Test the API:"
echo "   curl http://localhost:$TITANS_PORT/health"
echo ""
echo "4. Access Swagger UI:"
echo "   http://YOUR-SERVER-IP:$TITANS_PORT/docs"
echo ""
echo "=========================================="
