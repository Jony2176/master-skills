---
name: gemini-file-search
description: Implement Google Gemini File Search RAG system in Python for persistent document indexing and semantic retrieval. Use when building knowledge bases, document Q&A systems, chatbots with specialized knowledge, legal/medical/technical document assistants, or any application requiring semantic search over custom document collections. Covers File Search stores management, document upload/import, chunking configuration, metadata filtering, and citation extraction.
---

# Gemini File Search - RAG Implementation

Gemini File Search enables Retrieval Augmented Generation (RAG) with persistent document storage and semantic search.

## Quick Start

```python
from google import genai
from google.genai import types
import time
import os

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# 1. Create store
store = client.file_search_stores.create(config={'display_name': 'my-knowledge-base'})

# 2. Upload and index document
op = client.file_search_stores.upload_to_file_search_store(
    file='document.pdf',
    file_search_store_name=store.name,
    config={'display_name': 'my-document'}
)
while not op.done:
    time.sleep(5)
    op = client.operations.get(op)

# 3. Query with RAG
response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents="What does this document say about X?",
    config=types.GenerateContentConfig(
        tools=[types.Tool(file_search=types.FileSearch(file_search_store_names=[store.name]))]
    )
)
print(response.text)
```

## Installation

```bash
pip install google-genai --break-system-packages
```

Set API key: `export GEMINI_API_KEY="your-key"`

## Core Workflows

### 1. Store Management

```python
# Create
store = client.file_search_stores.create(config={'display_name': 'store-name'})

# List all
for store in client.file_search_stores.list():
    print(f"{store.name}: {store.display_name}")

# Get specific
store = client.file_search_stores.get(name='fileSearchStores/store-id')

# Delete (force=True removes even with documents)
client.file_search_stores.delete(name=store.name, config={'force': True})
```

### 2. Document Upload Methods

**Direct upload (recommended for new files):**
```python
op = client.file_search_stores.upload_to_file_search_store(
    file='path/to/file.pdf',
    file_search_store_name=store.name,
    config={'display_name': 'document-name'}
)
```

**Import existing File API file:**
```python
uploaded = client.files.upload(file='document.pdf', config={'name': 'temp-file'})
op = client.file_search_stores.import_file(
    file_search_store_name=store.name,
    file_name=uploaded.name
)
```

### 3. Wait for Indexing

```python
while not op.done:
    time.sleep(5)
    op = client.operations.get(op)
if op.error:
    raise Exception(f"Indexing failed: {op.error}")
```

### 4. Query with File Search

```python
response = client.models.generate_content(
    model="gemini-2.5-flash",  # or gemini-2.5-pro, gemini-3-pro-preview
    contents="Your question here",
    config=types.GenerateContentConfig(
        tools=[
            types.Tool(
                file_search=types.FileSearch(
                    file_search_store_names=[store.name]
                    # Optional: metadata_filter="author=John"
                )
            )
        ]
    )
)
```

## Advanced Features

### Chunking Configuration

Control how documents are split:

```python
op = client.file_search_stores.upload_to_file_search_store(
    file='large-document.pdf',
    file_search_store_name=store.name,
    config={
        'display_name': 'large-doc',
        'chunking_config': {
            'white_space_config': {
                'max_tokens_per_chunk': 200,  # Default varies
                'max_overlap_tokens': 20       # Overlap between chunks
            }
        }
    }
)
```

### Metadata for Filtering

Add metadata when importing:

```python
op = client.file_search_stores.import_file(
    file_search_store_name=store.name,
    file_name=uploaded.name,
    custom_metadata=[
        {"key": "category", "string_value": "legal"},
        {"key": "year", "numeric_value": 2024},
        {"key": "confidential", "string_value": "true"}
    ]
)
```

Filter during queries:

```python
config=types.GenerateContentConfig(
    tools=[
        types.Tool(
            file_search=types.FileSearch(
                file_search_store_names=[store.name],
                metadata_filter='category="legal" AND year>=2023'
            )
        )
    ]
)
```

### Extract Citations

```python
grounding = response.candidates[0].grounding_metadata
if grounding:
    for chunk in grounding.grounding_chunks:
        print(f"Source: {chunk.retrieved_context.uri}")
        print(f"Text: {chunk.retrieved_context.text[:200]}...")
```

## Supported Models

- `gemini-3-pro-preview`
- `gemini-2.5-pro`
- `gemini-2.5-flash` (recommended for cost)
- `gemini-2.5-flash-lite`

## Limits & Pricing

| Limit | Value |
|-------|-------|
| Max file size | 100 MB |
| Free tier storage | 1 GB |
| Tier 1 storage | 10 GB |
| Tier 2 storage | 100 GB |
| Tier 3 storage | 1 TB |

**Pricing:**
- Embeddings at indexing: $0.15/1M tokens
- Storage: Free
- Query embeddings: Free  
- Retrieved tokens: Normal context pricing

## Supported File Types

PDF, DOCX, XLSX, PPTX, TXT, MD, HTML, CSV, JSON, Python, JavaScript, and 100+ more text/code formats.

## References

- See `references/complete-examples.md` for full implementation patterns
- See `scripts/file_search_manager.py` for reusable management class
