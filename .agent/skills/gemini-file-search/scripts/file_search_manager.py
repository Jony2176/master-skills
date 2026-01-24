#!/usr/bin/env python3
"""
Gemini File Search Manager
Reusable class for managing File Search stores and documents.

Usage:
    from file_search_manager import FileSearchManager
    
    manager = FileSearchManager()
    manager.create_store("my-kb")
    manager.add_document("document.pdf")
    result = manager.query("What does this document say?")
"""

from google import genai
from google.genai import types
import time
import os
from pathlib import Path
from typing import Optional, List, Dict, Any


class FileSearchManager:
    """Manage Gemini File Search stores and documents."""
    
    SUPPORTED_MODELS = [
        "gemini-2.5-flash",      # Recommended for cost
        "gemini-2.5-flash-lite", # Cheapest
        "gemini-2.5-pro",        # Best quality
        "gemini-3-pro-preview",  # Latest
    ]
    
    def __init__(self, api_key: str = None, default_model: str = "gemini-2.5-flash"):
        """
        Initialize manager.
        
        Args:
            api_key: Gemini API key. Uses GEMINI_API_KEY env var if not provided.
            default_model: Model to use for queries.
        """
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        if not self.api_key:
            raise ValueError("API key required. Set GEMINI_API_KEY or pass api_key parameter.")
        
        self.client = genai.Client(api_key=self.api_key)
        self.default_model = default_model
        self.current_store = None
        self.current_store_name = None
    
    # ==================== Store Management ====================
    
    def create_store(self, display_name: str) -> str:
        """
        Create new File Search store.
        
        Args:
            display_name: Human-readable name for the store.
            
        Returns:
            Store resource name (e.g., 'fileSearchStores/abc123')
        """
        store = self.client.file_search_stores.create(
            config={'display_name': display_name}
        )
        self.current_store = store
        self.current_store_name = store.name
        return store.name
    
    def get_store(self, store_name: str) -> Any:
        """
        Get existing store by name.
        
        Args:
            store_name: Full resource name or just the ID.
        """
        if not store_name.startswith('fileSearchStores/'):
            store_name = f'fileSearchStores/{store_name}'
        
        store = self.client.file_search_stores.get(name=store_name)
        self.current_store = store
        self.current_store_name = store.name
        return store
    
    def list_stores(self) -> List[Dict]:
        """List all File Search stores."""
        stores = []
        for store in self.client.file_search_stores.list():
            stores.append({
                "name": store.name,
                "display_name": getattr(store, 'display_name', 'N/A'),
                "create_time": getattr(store, 'create_time', None)
            })
        return stores
    
    def delete_store(self, store_name: str = None, force: bool = False) -> bool:
        """
        Delete a File Search store.
        
        Args:
            store_name: Store to delete. Uses current store if not provided.
            force: If True, delete even if store has documents.
        """
        store_name = store_name or self.current_store_name
        if not store_name:
            raise ValueError("No store specified")
        
        self.client.file_search_stores.delete(
            name=store_name,
            config={'force': force}
        )
        
        if store_name == self.current_store_name:
            self.current_store = None
            self.current_store_name = None
        
        return True
    
    def use_store(self, store_name: str):
        """Set the current working store."""
        return self.get_store(store_name)
    
    # ==================== Document Management ====================
    
    def add_document(
        self,
        file_path: str,
        display_name: str = None,
        store_name: str = None,
        metadata: List[Dict] = None,
        chunk_size: int = None,
        chunk_overlap: int = None,
        wait: bool = True,
        timeout: int = 300
    ) -> Dict:
        """
        Add document to File Search store.
        
        Args:
            file_path: Path to file to upload.
            display_name: Name for the document. Uses filename if not provided.
            store_name: Target store. Uses current store if not provided.
            metadata: List of metadata dicts, e.g., [{"key": "author", "string_value": "John"}]
            chunk_size: Max tokens per chunk.
            chunk_overlap: Overlap tokens between chunks.
            wait: If True, wait for indexing to complete.
            timeout: Max seconds to wait for indexing.
            
        Returns:
            Dict with status and operation info.
        """
        store_name = store_name or self.current_store_name
        if not store_name:
            raise ValueError("No store specified. Create or select a store first.")
        
        display_name = display_name or Path(file_path).name
        
        config = {'display_name': display_name}
        
        if chunk_size or chunk_overlap:
            config['chunking_config'] = {
                'white_space_config': {}
            }
            if chunk_size:
                config['chunking_config']['white_space_config']['max_tokens_per_chunk'] = chunk_size
            if chunk_overlap:
                config['chunking_config']['white_space_config']['max_overlap_tokens'] = chunk_overlap
        
        # Direct upload method
        op = self.client.file_search_stores.upload_to_file_search_store(
            file=file_path,
            file_search_store_name=store_name,
            config=config
        )
        
        if not wait:
            return {"status": "processing", "operation": op}
        
        # Wait for completion
        start_time = time.time()
        while not op.done:
            if time.time() - start_time > timeout:
                return {"status": "timeout", "operation": op}
            time.sleep(3)
            op = self.client.operations.get(op)
        
        if op.error:
            return {"status": "error", "error": str(op.error), "operation": op}
        
        return {"status": "success", "operation": op}
    
    def add_document_with_metadata(
        self,
        file_path: str,
        metadata: List[Dict],
        display_name: str = None,
        store_name: str = None,
        wait: bool = True
    ) -> Dict:
        """
        Add document with custom metadata using import method.
        
        Args:
            file_path: Path to file.
            metadata: Metadata list, e.g.:
                [
                    {"key": "category", "string_value": "legal"},
                    {"key": "year", "numeric_value": 2024}
                ]
        """
        store_name = store_name or self.current_store_name
        if not store_name:
            raise ValueError("No store specified")
        
        # First upload to Files API
        uploaded = self.client.files.upload(
            file=file_path,
            config={'name': display_name or Path(file_path).stem}
        )
        
        # Import with metadata
        op = self.client.file_search_stores.import_file(
            file_search_store_name=store_name,
            file_name=uploaded.name,
            custom_metadata=metadata
        )
        
        if not wait:
            return {"status": "processing", "operation": op}
        
        while not op.done:
            time.sleep(3)
            op = self.client.operations.get(op)
        
        if op.error:
            return {"status": "error", "error": str(op.error)}
        
        return {"status": "success", "operation": op}
    
    # ==================== Query Methods ====================
    
    def query(
        self,
        question: str,
        store_name: str = None,
        model: str = None,
        metadata_filter: str = None,
        include_citations: bool = True
    ) -> Dict:
        """
        Query the File Search store.
        
        Args:
            question: Question to ask.
            store_name: Store to query. Uses current store if not provided.
            model: Model to use. Uses default_model if not provided.
            metadata_filter: Filter expression, e.g., 'category="legal" AND year>=2023'
            include_citations: If True, extract and return citations.
            
        Returns:
            Dict with response text and optional citations.
        """
        store_name = store_name or self.current_store_name
        if not store_name:
            raise ValueError("No store specified")
        
        model = model or self.default_model
        
        file_search_config = types.FileSearch(file_search_store_names=[store_name])
        if metadata_filter:
            file_search_config = types.FileSearch(
                file_search_store_names=[store_name],
                metadata_filter=metadata_filter
            )
        
        response = self.client.models.generate_content(
            model=model,
            contents=question,
            config=types.GenerateContentConfig(
                tools=[types.Tool(file_search=file_search_config)]
            )
        )
        
        result = {
            "response": response.text,
            "model": model,
            "store": store_name
        }
        
        if include_citations:
            result["citations"] = self._extract_citations(response)
        
        return result
    
    def query_multiple_stores(
        self,
        question: str,
        store_names: List[str],
        model: str = None
    ) -> Dict:
        """Query across multiple File Search stores."""
        model = model or self.default_model
        
        response = self.client.models.generate_content(
            model=model,
            contents=question,
            config=types.GenerateContentConfig(
                tools=[
                    types.Tool(
                        file_search=types.FileSearch(
                            file_search_store_names=store_names
                        )
                    )
                ]
            )
        )
        
        return {
            "response": response.text,
            "citations": self._extract_citations(response),
            "stores_queried": store_names
        }
    
    # ==================== Utilities ====================
    
    def _extract_citations(self, response) -> List[Dict]:
        """Extract citations from response."""
        citations = []
        
        try:
            grounding = response.candidates[0].grounding_metadata
            if grounding and hasattr(grounding, 'grounding_chunks'):
                for chunk in grounding.grounding_chunks:
                    ctx = chunk.retrieved_context
                    citations.append({
                        "source": getattr(ctx, 'uri', 'Unknown'),
                        "title": getattr(ctx, 'title', 'Unknown'),
                        "text": getattr(ctx, 'text', '')[:500]
                    })
        except (AttributeError, IndexError):
            pass
        
        return citations
    
    def health_check(self) -> Dict:
        """Check API connectivity and list stores."""
        try:
            stores = self.list_stores()
            return {
                "status": "healthy",
                "stores_count": len(stores),
                "api_connected": True
            }
        except Exception as e:
            return {
                "status": "unhealthy",
                "error": str(e),
                "api_connected": False
            }


# ==================== CLI Interface ====================

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Gemini File Search Manager CLI")
    parser.add_argument("command", choices=["list", "create", "delete", "upload", "query", "health"])
    parser.add_argument("--store", "-s", help="Store name")
    parser.add_argument("--file", "-f", help="File path for upload")
    parser.add_argument("--question", "-q", help="Question for query")
    parser.add_argument("--force", action="store_true", help="Force delete")
    
    args = parser.parse_args()
    
    manager = FileSearchManager()
    
    if args.command == "list":
        stores = manager.list_stores()
        print(f"Found {len(stores)} stores:")
        for s in stores:
            print(f"  - {s['name']}: {s['display_name']}")
    
    elif args.command == "create":
        if not args.store:
            print("Error: --store required")
            exit(1)
        name = manager.create_store(args.store)
        print(f"Created store: {name}")
    
    elif args.command == "delete":
        if not args.store:
            print("Error: --store required")
            exit(1)
        manager.delete_store(args.store, force=args.force)
        print(f"Deleted store: {args.store}")
    
    elif args.command == "upload":
        if not args.store or not args.file:
            print("Error: --store and --file required")
            exit(1)
        manager.use_store(args.store)
        result = manager.add_document(args.file)
        print(f"Upload status: {result['status']}")
    
    elif args.command == "query":
        if not args.store or not args.question:
            print("Error: --store and --question required")
            exit(1)
        manager.use_store(args.store)
        result = manager.query(args.question)
        print(f"\nResponse:\n{result['response']}")
        if result.get('citations'):
            print(f"\nCitations ({len(result['citations'])}):")
            for c in result['citations']:
                print(f"  - {c['source']}")
    
    elif args.command == "health":
        result = manager.health_check()
        print(f"Status: {result['status']}")
        if result['api_connected']:
            print(f"Stores: {result['stores_count']}")
