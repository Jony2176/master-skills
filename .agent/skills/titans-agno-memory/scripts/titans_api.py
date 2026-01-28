#!/usr/bin/env python3
"""
Titans Neural Memory API Server
================================

FastAPI server exposing Titans neural memory for AGNO agents.

Usage:
    python titans_api.py

Environment:
    TITANS_PORT: Server port (default: 8888)
    
Endpoints:
    GET  /health   - Check API status
    POST /store    - Store text in memory
    POST /retrieve - Retrieve similar memories
    GET  /memory   - List all stored items
    DELETE /memory - Clear all memory
"""

import os
import torch
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Import Titans
from titans_pytorch import NeuralMemory

# ============================================
# Configuration
# ============================================

PORT = int(os.getenv("TITANS_PORT", "8888"))
MEMORY_DIM = 128
CHUNK_SIZE = 32
DEVICE = "cuda" if torch.cuda.is_available() else "cpu"

# ============================================
# Initialize FastAPI
# ============================================

app = FastAPI(
    title="Titans Memory API",
    description="Neural long-term memory for AI agents",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============================================
# Initialize Neural Memory
# ============================================

memory = NeuralMemory(
    dim=MEMORY_DIM,
    chunk_size=CHUNK_SIZE,
)
memory.to(DEVICE)

# Text storage (maps to neural memory)
memory_texts: List[str] = []

# ============================================
# Text Encoder (Simple)
# ============================================

def encode_text(text: str) -> torch.Tensor:
    """
    Simple text encoder using character indices.
    For production, use sentence-transformers.
    """
    # Pad or truncate to MEMORY_DIM
    indices = [ord(c) % 256 for c in text[:MEMORY_DIM]]
    indices += [0] * (MEMORY_DIM - len(indices))
    
    # Normalize to [-1, 1]
    tensor = torch.tensor(indices, dtype=torch.float32)
    tensor = (tensor / 128.0) - 1.0
    
    return tensor.unsqueeze(0).unsqueeze(0).to(DEVICE)  # [1, 1, dim]

# ============================================
# Request/Response Models
# ============================================

class StoreRequest(BaseModel):
    text: str

class RetrieveRequest(BaseModel):
    query: str
    top_k: Optional[int] = 5

class HealthResponse(BaseModel):
    status: str
    items: int
    device: str
    memory_dim: int
    chunk_size: int

class StoreResponse(BaseModel):
    status: str
    items: int

class MemoryResponse(BaseModel):
    count: int
    items: List[str]

class RetrieveResponse(BaseModel):
    query: str
    results: List[str]

class ClearResponse(BaseModel):
    status: str
    items_removed: int

# ============================================
# Endpoints
# ============================================

@app.get("/health", response_model=HealthResponse)
def health_check():
    """Check API and memory status."""
    return HealthResponse(
        status="ok",
        items=len(memory_texts),
        device=DEVICE,
        memory_dim=MEMORY_DIM,
        chunk_size=CHUNK_SIZE
    )

@app.post("/store", response_model=StoreResponse)
def store_memory(req: StoreRequest):
    """Store text in neural memory."""
    if not req.text.strip():
        raise HTTPException(status_code=400, detail="Text cannot be empty")
    
    try:
        # Encode and store in neural memory
        encoded = encode_text(req.text)
        
        # Expand to chunk_size for proper processing
        seq = encoded.expand(-1, CHUNK_SIZE, -1)
        
        # Process through memory (updates internal state)
        with torch.no_grad():
            _ = memory(seq)
        
        # Store text reference
        memory_texts.append(req.text)
        
        return StoreResponse(status="stored", items=len(memory_texts))
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/retrieve", response_model=RetrieveResponse)
def retrieve_memory(req: RetrieveRequest):
    """Retrieve memories similar to query."""
    if not req.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty")
    
    # Simple text matching (for true semantic search, use embeddings)
    query_lower = req.query.lower()
    results = [
        text for text in memory_texts 
        if query_lower in text.lower() or any(
            word in text.lower() for word in query_lower.split()
        )
    ][:req.top_k]
    
    return RetrieveResponse(query=req.query, results=results)

@app.get("/memory", response_model=MemoryResponse)
def list_memory():
    """List all stored memories."""
    return MemoryResponse(count=len(memory_texts), items=memory_texts.copy())

@app.delete("/memory", response_model=ClearResponse)
def clear_memory():
    """Clear all stored memories."""
    global memory, memory_texts
    
    count = len(memory_texts)
    memory_texts.clear()
    
    # Reinitialize neural memory
    memory = NeuralMemory(dim=MEMORY_DIM, chunk_size=CHUNK_SIZE)
    memory.to(DEVICE)
    
    return ClearResponse(status="cleared", items_removed=count)

# ============================================
# Main
# ============================================

if __name__ == "__main__":
    print("=" * 50)
    print("🧠 Titans Neural Memory API")
    print("=" * 50)
    print(f"📍 URL: http://0.0.0.0:{PORT}")
    print(f"📚 Docs: http://0.0.0.0:{PORT}/docs")
    print(f"🔧 Device: {DEVICE}")
    print(f"📐 Memory Dim: {MEMORY_DIM}")
    print(f"📦 Chunk Size: {CHUNK_SIZE}")
    print("=" * 50)
    
    uvicorn.run(app, host="0.0.0.0", port=PORT)
