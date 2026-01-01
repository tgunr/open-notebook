#!/usr/bin/env python3
"""
MCP Server Wrapper for Memory-Notebook Integration

Wrapper MCP server that extends basic-memory functionality to automatically
create notebook entries when memories are created.
"""

import os
import json
from typing import Optional, Dict, Any, List
from datetime import datetime

# Import the memory integration module
from memory_integration import MemoryNotebookIntegration

# Import the API client from the api directory
# Note: This uses absolute import since parent directory is in sys.path
from api.client import APIClient


class MemoryNotebookMCPWrapper:
    """
    MCP Server wrapper that extends basic-memory with notebook integration.
    """
    
    def __init__(self, open_notebook_url: str = "http://pve.local:8205",
                 auth_token: Optional[str] = None):
        """
        Initialize the MCP wrapper.
        
        Args:
            open_notebook_url: URL of Open Notebook instance
            auth_token: Optional authentication token
        """
        self.integration = MemoryNotebookIntegration(open_notebook_url, auth_token)
        self.enabled = True
    
    def enable_integration(self, enabled: bool = True):
        """Enable or disable the notebook integration."""
        self.enabled = enabled
    
    def is_enabled(self) -> bool:
        """Check if integration is enabled."""
        return self.enabled
    
    def create_memory_with_notebook(self, memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Create a memory and automatically create corresponding notebook entry.
        
        Args:
            memory_data: Memory data dictionary
            
        Returns:
            Dictionary containing both memory and notebook creation results
            
        Raises:
            Exception: If both memory creation and notebook creation fail
        """
        result = {
            'memory': memory_data,
            'notebook': None,
            'success': False,
            'error': None
        }
        
        if not self.enabled:
            result['success'] = True
            result['notebook'] = {'skipped': 'Integration disabled'}
            return result
        
        try:
            # Create the notebook entry
            notebook_entry = self.integration.create_notebook_entry_from_memory(memory_data)
            result['notebook'] = notebook_entry
            result['success'] = True
            
        except Exception as e:
            result['error'] = str(e)
            result['success'] = False
        
        return result
    
    def recreate_memory_as_notebook_entry(self, memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Recreate a specific memory as a notebook entry.
        
        Args:
            memory_data: Memory data dictionary
            
        Returns:
            Result dictionary
        """
        return self.integration.recreate_memory_as_notebook_entry(memory_data)
    
    def migrate_existing_memories(self, memories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Migrate existing memories to notebook entries.
        
        Args:
            memories: List of memory data dictionaries
            
        Returns:
            Migration statistics
        """
        return self.integration.migrate_existing_memories(memories)
    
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
        return self.integration.batch_migrate_all_memories(memories, batch_size)
    
    def get_health_status(self) -> Dict[str, Any]:
        """
        Get health status of the integration.
        
        Returns:
            Health status dictionary
        """
        return {
            'enabled': self.enabled,
            'integration_health': self.integration.get_health_status()
        }
    
    def handle_memory_operation(self, operation: str, 
                               memory_data: Optional[Dict[str, Any]] = None,
                               memories: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Handle memory operations and trigger notebook integration.
        
        Args:
            operation: Operation type (create, recreate, migrate, batch_migrate)
            memory_data: Single memory data for create/recreate operations
            memories: List of memories for migrate/batch_migrate operations
            
        Returns:
            Operation result
            
        Raises:
            ValueError: If invalid operation or missing required parameters
        """
        if operation == 'create':
            if memory_data is None:
                raise ValueError("memory_data is required for create operation")
            return self.create_memory_with_notebook(memory_data)
            
        elif operation == 'recreate':
            if memory_data is None:
                raise ValueError("memory_data is required for recreate operation")
            return self.recreate_memory_as_notebook_entry(memory_data)
            
        elif operation == 'migrate':
            if memories is None:
                raise ValueError("memories is required for migrate operation")
            return self.migrate_existing_memories(memories)
            
        elif operation == 'batch_migrate':
            if memories is None:
                raise ValueError("memories is required for batch_migrate operation")
            return self.batch_migrate_all_memories(memories)
            
        else:
            raise ValueError(f"Unknown operation: {operation}")
    
    def process_memory_event(self, event_type: str, 
                           memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process memory events and trigger appropriate actions.
        
        Args:
            event_type: Type of event (created, updated, deleted)
            memory_data: Memory data dictionary
            
        Returns:
            Processing result
        """
        result = {
            'event_type': event_type,
            'memory_id': memory_data.get('id'),
            'success': False,
            'action': None,
            'error': None
        }
        
        if not self.enabled:
            result['success'] = True
            result['action'] = 'skipped'
            return result
        
        try:
            if event_type == 'created':
                # Create notebook entry for new memory
                notebook_entry = self.integration.create_notebook_entry_from_memory(memory_data)
                result['action'] = 'notebook_created'
                result['notebook_id'] = notebook_entry.get('id')
                result['success'] = True
                
            elif event_type == 'updated':
                # Update existing notebook entry
                # Note: This would require additional logic to find and update
                # the corresponding notebook entry
                result['action'] = 'update_not_supported'
                result['success'] = True
                
            elif event_type == 'deleted':
                # Delete corresponding notebook entry
                # Note: This would require additional logic to find and delete
                # the corresponding notebook entry
                result['action'] = 'delete_not_supported'
                result['success'] = True
                
            else:
                result['error'] = f"Unknown event type: {event_type}"
                
        except Exception as e:
            result['error'] = str(e)
        
        return result
    
    def get_integration_config(self) -> Dict[str, Any]:
        """
        Get current integration configuration.
        
        Returns:
            Configuration dictionary
        """
        return {
            'enabled': self.enabled,
            'open_notebook_url': self.integration.client.base_url,
            'auth_token_available': bool(self.integration.client.headers.get('Authorization'))
        }