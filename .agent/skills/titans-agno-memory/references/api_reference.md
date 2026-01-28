# Titans Memory API Reference

Complete API documentation for the Titans Neural Memory server.

## Base URL

```
http://168.231.98.115:8888
```

## Authentication

No authentication required (internal network only).

## Endpoints

### GET /health

Check API status and memory state.

**Response:**
```json
{
  "status": "ok",
  "items": 5,
  "device": "cpu",
  "memory_dim": 128,
  "chunk_size": 32
}
```

### POST /store

Store text in neural memory.

**Request Body:**
```json
{
  "text": "string (required)"
}
```

**Response:**
```json
{
  "status": "stored",
  "items": 6
}
```

**Example:**
```python
import httpx

response = httpx.post(
    "http://168.231.98.115:8888/store",
    json={"text": "Client Maria has a court hearing on Monday"}
)
print(response.json())  # {"status": "stored", "items": 1}
```

### POST /retrieve

Retrieve memories similar to a query (semantic search).

**Request Body:**
```json
{
  "query": "string (required)",
  "top_k": 5  // optional, default 5
}
```

**Response:**
```json
{
  "query": "court hearing",
  "results": [
    "Client Maria has a court hearing on Monday",
    "Hearing scheduled for case #12345"
  ]
}
```

**Note:** Current implementation uses simple text matching. Full semantic search requires sentence-transformers integration.

### GET /memory

List all stored memories.

**Response:**
```json
{
  "count": 3,
  "items": [
    "Memory item 1",
    "Memory item 2", 
    "Memory item 3"
  ]
}
```

### DELETE /memory

Clear all stored memories.

**Response:**
```json
{
  "status": "cleared",
  "items_removed": 3
}
```

## Error Responses

All endpoints return errors in this format:

```json
{
  "detail": "Error description"
}
```

**Common HTTP Status Codes:**
- `200` - Success
- `400` - Bad request (missing required fields)
- `500` - Internal server error

## Rate Limits

No rate limits on internal network. For production, implement rate limiting at nginx/reverse proxy level.

## Memory Persistence

**Current Implementation:** In-memory only (resets on server restart)

**For Persistence:** Add file-based or database storage:

```python
# Example: Save to JSON on each store
import json

def persist_memory():
    with open("memory_backup.json", "w") as f:
        json.dump(memory_texts, f)
```

## Configuration

Environment variables in `/opt/titans-agno/.env`:

```bash
OPENROUTER_API_KEY=sk-or-v1-xxx
MODEL_ID=google/gemini-2.5-flash
TITANS_PORT=8888
```

## Neural Memory Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `dim` | 128 | Memory dimension |
| `chunk_size` | 32 | Processing chunk size |
| `device` | cpu | Compute device |
| `max_items` | Unlimited | No hard limit (RAM dependent) |

## Integration Examples

### cURL

```bash
# Store
curl -X POST http://168.231.98.115:8888/store \
  -H "Content-Type: application/json" \
  -d '{"text": "Important information"}'

# Query
curl http://168.231.98.115:8888/memory

# Health check
curl http://168.231.98.115:8888/health
```

### Python (httpx)

```python
import httpx

client = httpx.Client(base_url="http://168.231.98.115:8888")

# Store
client.post("/store", json={"text": "Data to remember"})

# Query
memories = client.get("/memory").json()

# Health
status = client.get("/health").json()
```

### JavaScript (fetch)

```javascript
// Store
await fetch("http://168.231.98.115:8888/store", {
  method: "POST",
  headers: {"Content-Type": "application/json"},
  body: JSON.stringify({text: "Data to remember"})
});

// Query
const memories = await fetch("http://168.231.98.115:8888/memory")
  .then(r => r.json());
```
