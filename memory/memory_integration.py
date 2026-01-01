#!/usr/bin/env python3
"""
Memory-Notebook Integration Module

Module that handles the integration between basic-memory MCP server and Open Notebook.
Provides functionality to automatically create notebook entries from memory operations.
"""

import os
import json
import sys
from typing import Optional, Dict, Any, List
from datetime import datetime

# Add the parent directory to Python path to allow api imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Debug flag for development
debug_mode = os.environ.get("DEBUG_MODE", "false").lower() == "false"

if debug_mode:
    print(f"🔧 DEBUG MODE ENABLED")
    print(f"📁 Current working directory: {os.getcwd()}")
    print(f"🐍 Python path: {sys.path}")
    print(f"📂 Project root: {os.path.dirname(os.path.dirname(os.path.abspath(__file__)))}")

# Import the Open Notebook client from the api directory
try:
    from api.client import APIClient
    if debug_mode:
        print("✅ SUCCESS: APIClient imported successfully")
except ImportError as e:
    if debug_mode:
        print(f"❌ IMPORT ERROR: Failed to import APIClient: {e}")
        print("💡 TIP: Make sure all dependencies are installed (loguru, httpx, etc.)")
        print("💡 TIP: Try running: pip install loguru httpx")
    raise


class MemoryNotebookIntegration:
    """
    Integration class that handles communication between memory operations
    and Open Notebook API.
    """
    
    def __init__(self, open_notebook_url: str = "http://pve.local:8205",
                 auth_token: Optional[str] = None):
        """
        Initialize the integration.
         
        Args:
            open_notebook_url: URL of Open Notebook instance
            auth_token: Optional authentication token
        """
        self.client = APIClient(base_url=open_notebook_url)
        # Set auth token as environment variable if provided
        if auth_token:
            import os
            os.environ["OPEN_NOTEBOOK_PASSWORD"] = auth_token
        
        # Define notebook structure mapping from memory categories
        self.category_notebook_mapping = {
            'system-updates': 'System Updates',
            'MCP': 'MCP Server',
            'servers': 'Servers',
            'rules': 'Rules and Policies',
            'maintenance': 'Maintenance Logs',
            'config': 'Configuration Changes',
            'issues': 'Issue Resolution',
            'default': 'General Notes'
        }
    
    def _get_notebook_name_for_memory(self, memory_data: Dict[str, Any]) -> str:
        """
        Determine the appropriate notebook name based on memory category.
        
        Args:
            memory_data: Memory data dictionary
            
        Returns:
            Notebook name string
        """
        # Extract category from memory data
        category = memory_data.get('category', 'default')
        
        # Use mapping or default to 'default'
        return self.category_notebook_mapping.get(category, self.category_notebook_mapping['default'])
    
    def _create_notebook_entry_data(self, memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create notebook entry data from memory data.
        
        Args:
            memory_data: Memory data dictionary
            
        Returns:
            Notebook entry data dictionary
        """
        # Extract relevant fields from memory data
        title = memory_data.get('title', memory_data.get('name', 'Untitled Memory'))
        content = memory_data.get('content', memory_data.get('description', ''))
        
        # Create notebook entry structure
        notebook_entry = {
            'title': title,
            'content': content,
            'tags': [],
            'metadata': {
                'source': 'memory',
                'memory_id': memory_data.get('id'),
                'memory_category': memory_data.get('category'),
                'created_at': memory_data.get('created_at', datetime.now().isoformat())
            }
        }
        
        # Add tags based on memory category
        category = memory_data.get('category', 'default')
        if category:
            notebook_entry['tags'].append(category)
        
        # Add additional metadata if available
        if 'entityType' in memory_data:
            notebook_entry['tags'].append(memory_data['entityType'])
            notebook_entry['metadata']['entity_type'] = memory_data['entityType']
        
        return notebook_entry
    
    def _memory_already_exists(self, memory_data: Dict[str, Any]) -> bool:
        """
        Check if a memory with the same ID already exists as a note.
        
        Args:
            memory_data: Memory data dictionary
            
        Returns:
            True if memory already exists, False otherwise
        """
        memory_id = memory_data.get('id')
        if not memory_id:
            return False
            
        # Get all notes and check if any have the same memory_id in metadata
        try:
            notes = self.client.get_notes()
            for note in notes:
                metadata = note.get('metadata', {})
                # Check multiple ways the memory_id might be stored
                if (metadata.get('memory_id') == memory_id or
                    metadata.get('source_id') == memory_id or
                    metadata.get('external_id') == memory_id):
                    print(f"🔍 Found existing memory: {memory_id} in note '{note.get('title')}'")
                    return True
                
                # Also check if the content matches exactly (for extra safety)
                if note.get('content') == memory_data.get('content'):
                    print(f"🔍 Found existing memory by content match: {memory_id}")
                    return True
                    
        except Exception as e:
            # If we can't connect or get notes, assume it doesn't exist
            # to avoid preventing new memory creation
            print(f"⚠️  Could not check for duplicates: {e}")
            return False
            
        return False
    
    def create_notebook_entry_from_memory(self, memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a notebook entry from memory data.
        
        Args:
            memory_data: Memory data dictionary
            
        Returns:
            Created notebook entry data or existing note if duplicate
            
        Raises:
            Exception: If notebook creation fails
        """
        # Check for duplicates first
        if self._memory_already_exists(memory_data):
            print(f"⚠️  Memory already exists: {memory_data.get('id')} - Skipping duplicate")
            return {
                'success': True,
                'message': 'Memory already exists, duplicate prevented',
                'memory_id': memory_data.get('id'),
                'existing': True
            }
        
        # Determine notebook name
        notebook_name = self._get_notebook_name_for_memory(memory_data)
        
        # Create notebook entry data
        notebook_entry_data = self._create_notebook_entry_data(memory_data)
        
        # First, find or create the notebook
        notebooks = self.client.get_notebooks()
        notebook = None
        
        # Try to find existing notebook by name
        for nb in notebooks:
            if nb.get('name') == notebook_name:
                notebook = nb
                break
        
        # If notebook doesn't exist, create it
        if not notebook:
            notebook = self.client.create_notebook(notebook_name, f"Notebook for {notebook_name} category")
        
        # Create the note within the notebook using the client
        result = self.client.create_note(
            content=notebook_entry_data['content'],
            title=notebook_entry_data['title'],
            note_type="human",  # or "ai" depending on your preference
            notebook_id=notebook['id']
        )
        
        return result
    
    def recreate_memory_as_notebook_entry(self, memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recreate a specific memory as a notebook entry.
        
        Args:
            memory_data: Memory data dictionary
            
        Returns:
            Result dictionary with success status and created entry
        """
        try:
            notebook_entry = self.create_notebook_entry_from_memory(memory_data)
            return {
                'success': True,
                'notebook_entry': notebook_entry,
                'memory_id': memory_data.get('id'),
                'error': None
            }
        except Exception as e:
            return {
                'success': False,
                'notebook_entry': None,
                'memory_id': memory_data.get('id'),
                'error': str(e)
            }
    
    def migrate_existing_memories(self, memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Migrate existing memories to notebook entries.
        
        Args:
            memories: List of memory data dictionaries
            
        Returns:
            Migration statistics
        """
        stats = {
            'total': len(memories),
            'success': 0,
            'failed': 0,
            'errors': []
        }
        
        for memory in memories:
            try:
                self.create_notebook_entry_from_memory(memory)
                stats['success'] += 1
            except Exception as e:
                stats['failed'] += 1
                stats['errors'].append({
                    'memory_id': memory.get('id'),
                    'error': str(e)
                })
        
        return stats
    
    def batch_migrate_all_memories(self, memories: List[Dict[str, Any]], 
                                   batch_size: int = 10) -> Dict[str, Any]:
        """
        Batch migrate all memories to notebook entries.
        
        Args:
            memories: List of memory data dictionaries
            batch_size: Number of memories to process per batch
            
        Returns:
            Migration statistics
        """
        total_memories = len(memories)
        stats = {
            'total': total_memories,
            'processed': 0,
            'success': 0,
            'failed': 0,
            'batches': 0,
            'errors': []
        }
        
        # Process in batches
        for i in range(0, total_memories, batch_size):
            batch = memories[i:i + batch_size]
            batch_stats = self.migrate_existing_memories(batch)
            
            stats['processed'] += len(batch)
            stats['success'] += batch_stats['success']
            stats['failed'] += batch_stats['failed']
            stats['errors'].extend(batch_stats['errors'])
            stats['batches'] += 1
        
        return stats
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get health status of the integration.
        
        Returns:
            Health status dictionary
        """
        # Check if client is properly initialized and can connect
        client_healthy = True
        try:
            # Try to get notebooks as a simple health check
            self.client.get_notebooks()
        except Exception:
            client_healthy = False
        
        return {
            'client_healthy': client_healthy,
            'notebook_mapping': list(self.category_notebook_mapping.keys()),
            'timestamp': datetime.now().isoformat()
        }
    
    def get_notebook_structure(self) -> Dict[str, Any]:
        """
        Get the notebook structure mapping.
        
        Returns:
            Notebook structure mapping
        """
        return self.category_notebook_mapping