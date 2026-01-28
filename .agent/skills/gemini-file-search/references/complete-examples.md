# Complete Implementation Examples

## Example 1: Knowledge Base Chatbot

```python
"""
Multi-document knowledge base with conversation history
"""
from google import genai
from google.genai import types
import time
import os

class KnowledgeBaseChatbot:
    def __init__(self, store_name: str, api_key: str = None):
        self.client = genai.Client(api_key=api_key or os.environ.get("GEMINI_API_KEY"))
        self.store_name = store_name
        self.conversation_history = []
        self.store = None
        
    def create_or_get_store(self) -> str:
        """Create store if not exists, or get existing."""
        try:
            self.store = self.client.file_search_stores.get(name=f'fileSearchStores/{self.store_name}')
        except:
            self.store = self.client.file_search_stores.create(
                config={'display_name': self.store_name}
            )
        return self.store.name
    
    def add_document(self, file_path: str, display_name: str = None, metadata: list = None):
        """Add document to knowledge base."""
        config = {'display_name': display_name or os.path.basename(file_path)}
        
        op = self.client.file_search_stores.upload_to_file_search_store(
            file=file_path,
            file_search_store_name=self.store.name,
            config=config
        )
        
        while not op.done:
            time.sleep(3)
            op = self.client.operations.get(op)
            
        if op.error:
            raise Exception(f"Upload failed: {op.error}")
        return True
    
    def chat(self, user_message: str, metadata_filter: str = None) -> dict:
        """Chat with RAG-enhanced context."""
        self.conversation_history.append({"role": "user", "content": user_message})
        
        # Build context from history
        context = "\n".join([
            f"{msg['role'].upper()}: {msg['content']}" 
            for msg in self.conversation_history[-10:]  # Last 10 messages
        ])
        
        file_search_config = types.FileSearch(file_search_store_names=[self.store.name])
        if metadata_filter:
            file_search_config = types.FileSearch(
                file_search_store_names=[self.store.name],
                metadata_filter=metadata_filter
            )
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"Conversation context:\n{context}\n\nAnswer the latest user question using the knowledge base.",
            config=types.GenerateContentConfig(
                tools=[types.Tool(file_search=file_search_config)]
            )
        )
        
        assistant_message = response.text
        self.conversation_history.append({"role": "assistant", "content": assistant_message})
        
        # Extract citations
        citations = []
        if response.candidates[0].grounding_metadata:
            for chunk in response.candidates[0].grounding_metadata.grounding_chunks:
                citations.append({
                    "source": chunk.retrieved_context.uri,
                    "text": chunk.retrieved_context.text[:300]
                })
        
        return {
            "response": assistant_message,
            "citations": citations
        }

# Usage
bot = KnowledgeBaseChatbot("nexum-legal-kb")
bot.create_or_get_store()
bot.add_document("contratos/template_nda.pdf", "NDA Template")
bot.add_document("contratos/template_servicios.pdf", "Service Agreement")

result = bot.chat("¿Cuáles son las cláusulas principales del NDA?")
print(result["response"])
for cite in result["citations"]:
    print(f"  Fuente: {cite['source']}")
```

## Example 2: Document Categorization System

```python
"""
Upload documents with metadata for filtered retrieval
"""
from google import genai
from google.genai import types
import time
import os
from pathlib import Path

class DocumentCategorizer:
    def __init__(self, store_name: str):
        self.client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
        self.store = self.client.file_search_stores.create(
            config={'display_name': store_name}
        )
    
    def add_document(self, file_path: str, category: str, tags: list = None, year: int = None):
        """Add document with categorization metadata."""
        metadata = [{"key": "category", "string_value": category}]
        
        if tags:
            metadata.append({"key": "tags", "string_value": ",".join(tags)})
        if year:
            metadata.append({"key": "year", "numeric_value": year})
        
        # First upload to Files API
        uploaded = self.client.files.upload(
            file=file_path,
            config={'name': Path(file_path).stem}
        )
        
        # Then import with metadata
        op = self.client.file_search_stores.import_file(
            file_search_store_name=self.store.name,
            file_name=uploaded.name,
            custom_metadata=metadata
        )
        
        while not op.done:
            time.sleep(3)
            op = self.client.operations.get(op)
        
        return True
    
    def query_category(self, question: str, category: str) -> str:
        """Query only documents in specific category."""
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=question,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=[self.store.name],
                            metadata_filter=f'category="{category}"'
                        )
                    )
                ]
            )
        )
        return response.text
    
    def query_year_range(self, question: str, start_year: int, end_year: int) -> str:
        """Query documents within year range."""
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=question,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=[self.store.name],
                            metadata_filter=f'year>={start_year} AND year<={end_year}'
                        )
                    )
                ]
            )
        )
        return response.text

# Usage
categorizer = DocumentCategorizer("legal-docs-2024")
categorizer.add_document("doc1.pdf", category="contracts", tags=["nda", "confidential"], year=2024)
categorizer.add_document("doc2.pdf", category="litigation", tags=["civil"], year=2023)

# Query only contracts
result = categorizer.query_category("What are the termination clauses?", "contracts")
```

## Example 3: Batch Document Processor

```python
"""
Process multiple documents efficiently with progress tracking
"""
from google import genai
from google.genai import types
import time
import os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

class BatchProcessor:
    def __init__(self, store_name: str, max_workers: int = 3):
        self.client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
        self.store = self.client.file_search_stores.create(
            config={'display_name': store_name}
        )
        self.max_workers = max_workers
        self.results = []
    
    def _upload_single(self, file_path: str) -> dict:
        """Upload single file and wait for completion."""
        try:
            op = self.client.file_search_stores.upload_to_file_search_store(
                file=file_path,
                file_search_store_name=self.store.name,
                config={
                    'display_name': Path(file_path).name,
                    'chunking_config': {
                        'white_space_config': {
                            'max_tokens_per_chunk': 300,
                            'max_overlap_tokens': 30
                        }
                    }
                }
            )
            
            while not op.done:
                time.sleep(3)
                op = self.client.operations.get(op)
            
            return {"file": file_path, "status": "success", "error": None}
        except Exception as e:
            return {"file": file_path, "status": "failed", "error": str(e)}
    
    def process_directory(self, directory: str, extensions: list = None) -> list:
        """Process all matching files in directory."""
        extensions = extensions or ['.pdf', '.docx', '.txt', '.md']
        files = []
        
        for ext in extensions:
            files.extend(Path(directory).glob(f'**/*{ext}'))
        
        print(f"Found {len(files)} files to process")
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {executor.submit(self._upload_single, str(f)): f for f in files}
            
            for i, future in enumerate(as_completed(futures)):
                result = future.result()
                self.results.append(result)
                status = "✓" if result["status"] == "success" else "✗"
                print(f"[{i+1}/{len(files)}] {status} {result['file']}")
        
        success = sum(1 for r in self.results if r["status"] == "success")
        print(f"\nCompleted: {success}/{len(files)} successful")
        
        return self.results

# Usage
processor = BatchProcessor("company-docs-batch")
results = processor.process_directory("./documents", extensions=['.pdf', '.docx'])
```

## Example 4: Multi-Store Query Router

```python
"""
Route queries to appropriate knowledge bases based on intent
"""
from google import genai
from google.genai import types
import os

class QueryRouter:
    def __init__(self):
        self.client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
        self.stores = {}
    
    def register_store(self, name: str, store_id: str, description: str):
        """Register a store with its purpose description."""
        self.stores[name] = {
            "id": store_id,
            "description": description
        }
    
    def _classify_intent(self, query: str) -> str:
        """Use Gemini to classify query intent."""
        store_descriptions = "\n".join([
            f"- {name}: {info['description']}" 
            for name, info in self.stores.items()
        ])
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=f"""Classify this query into one of these categories:
{store_descriptions}

Query: {query}

Respond with ONLY the category name, nothing else."""
        )
        
        return response.text.strip()
    
    def query(self, question: str, auto_route: bool = True) -> dict:
        """Query with automatic or manual routing."""
        if auto_route:
            store_name = self._classify_intent(question)
            if store_name not in self.stores:
                store_name = list(self.stores.keys())[0]  # Default to first
        else:
            store_name = list(self.stores.keys())[0]
        
        store_id = self.stores[store_name]["id"]
        
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=question,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=[store_id]
                        )
                    )
                ]
            )
        )
        
        return {
            "routed_to": store_name,
            "response": response.text
        }

# Usage
router = QueryRouter()
router.register_store("legal", "fileSearchStores/legal-kb", "Legal contracts, NDAs, agreements")
router.register_store("hr", "fileSearchStores/hr-kb", "HR policies, employee handbook, benefits")
router.register_store("tech", "fileSearchStores/tech-kb", "Technical documentation, APIs, code")

result = router.query("What's our vacation policy?")
print(f"Routed to: {result['routed_to']}")
print(result['response'])
```

## Example 5: Citation Validator

```python
"""
Validate and format citations from File Search responses
"""
from google import genai
from google.genai import types
import os

class CitationValidator:
    def __init__(self, store_name: str):
        self.client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
        self.store_name = store_name
    
    def query_with_validation(self, question: str, require_citations: bool = True) -> dict:
        """Query and validate that response has proper citations."""
        response = self.client.models.generate_content(
            model="gemini-2.5-flash",
            contents=question,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=[self.store_name]
                        )
                    )
                ]
            )
        )
        
        citations = []
        grounding = response.candidates[0].grounding_metadata
        
        if grounding and grounding.grounding_chunks:
            for chunk in grounding.grounding_chunks:
                ctx = chunk.retrieved_context
                citations.append({
                    "source": ctx.uri,
                    "title": getattr(ctx, 'title', 'Unknown'),
                    "text": ctx.text,
                    "relevance_score": getattr(chunk, 'relevance_score', None)
                })
        
        is_grounded = len(citations) > 0
        
        if require_citations and not is_grounded:
            return {
                "response": None,
                "error": "No citations found - response may not be grounded in documents",
                "is_grounded": False,
                "citations": []
            }
        
        return {
            "response": response.text,
            "error": None,
            "is_grounded": is_grounded,
            "citations": citations,
            "citation_count": len(citations)
        }
    
    def format_response_with_citations(self, result: dict) -> str:
        """Format response with inline citations."""
        if not result["is_grounded"]:
            return f"⚠️ {result['error']}"
        
        output = [result["response"], "\n\n📚 Sources:"]
        
        for i, cite in enumerate(result["citations"], 1):
            output.append(f"\n[{i}] {cite['source']}")
            output.append(f"    \"{cite['text'][:150]}...\"")
        
        return "\n".join(output)

# Usage
validator = CitationValidator("fileSearchStores/legal-kb")
result = validator.query_with_validation("What are the confidentiality terms?")
print(validator.format_response_with_citations(result))
```
