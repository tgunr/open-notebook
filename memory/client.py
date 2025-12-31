#!/usr/bin/env python3
"""
Open Notebook API Client

A Python client for interacting with the Open Notebook REST API.
Handles notebook and note creation, retrieval, and management.
"""

import os
from typing import Optional, Dict, Any, List, Union

# Import the API client from the api directory
from api.client import APIClient


class OpenNotebookClient:
    """Client for interacting with Open Notebook API"""
    
    def __init__(self, base_url: str = "http://pve.local:8205", auth_token: Optional[str] = None):
        """
        Initialize the Open Notebook client.
        
        Args:
            base_url: Base URL of Open Notebook instance
            auth_token: Optional authentication token
        """
        self.base_url = base_url.rstrip('/')
        self.auth_token = auth_token
        
        # Initialize the API client
        self.api_client = APIClient(base_url)
        
        # Set authentication token if provided
        if self.auth_token:
            self.api_client.headers["Authorization"] = f"Bearer {self.auth_token}"
    
    def create_notebook(self, name: str, description: str = "") -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Create a new notebook.
        
        Args:
            name: Name of the notebook
            description: Optional description
            
        Returns:
            Created notebook data
        """
        return self.api_client.create_notebook(name, description)
    
    def get_notebooks(self) -> List[Dict[str, Any]]:
        """
        Get all notebooks.
        
        Returns:
            List of notebooks
        """
        return self.api_client.get_notebooks()
    
    def find_notebook_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Find a notebook by name.
        
        Args:
            name: Name of notebook to find
            
        Returns:
            Notebook data if found, None otherwise
        """
        notebooks = self.get_notebooks()
        for notebook in notebooks:
            if notebook.get('name') == name:
                return notebook
        return None
    
    def create_note(self, notebook_id: str, title: str, content: str,
                   tags: Optional[List[str]] = None) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Create a new note in a notebook.
        
        Args:
            notebook_id: ID of the notebook
            title: Title of the note
            content: Content of the note
            tags: Optional list of tags
            
        Returns:
            Created note data
        """
        # Prepare the note data
        note_data = {
            "content": content,
            "title": title,
            "note_type": "human"
        }
        
        if tags:
            note_data["tags"] = tags
        
        return self.api_client.create_note(content, title, "human", notebook_id)
    
    def get_notes(self, notebook_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get notes, optionally filtered by notebook.
        
        Args:
            notebook_id: Optional notebook ID to filter by
            
        Returns:
            List of notes
        """
        return self.api_client.get_notes(notebook_id)
    
    def search_notes(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search notes using vector search.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching notes
        """
        # Use the search API to find notes
        search_result = self.api_client.search(
            query=query,
            search_type="text",
            limit=limit,
            search_sources=False,
            search_notes=True
        )
        
        # Extract notes from the search result
        notes = []
        if isinstance(search_result, dict) and 'results' in search_result:
            notes = [item for item in search_result['results'] if item.get('type') == 'note']
        
        return notes
    
    def health_check(self) -> bool:
        """
        Check if Open Notebook service is available.
        
        Returns:
            True if service is available, False otherwise
        """
        try:
            # Try a simple health check endpoint or just get notebooks
            self.get_notebooks()
            return True
        except Exception:
            return False
    
    def create_notebook_entry(self, notebook_name: str, entry_data: Dict[str, Any]) -> Union[Dict[str, Any], List[Dict[str, Any]]]:
        """
        Create a notebook entry in the specified notebook.
        
        Args:
            notebook_name: Name of the notebook
            entry_data: Data for the notebook entry
            
        Returns:
            Created notebook entry data
        """
        # Find the notebook by name
        notebook = self.find_notebook_by_name(notebook_name)
        
        if not notebook:
            # Create the notebook if it doesn't exist
            notebook = self.create_notebook(notebook_name)
        
        # Create the note in the notebook
        note = self.create_note(
            notebook_id=notebook.get('id'),
            title=entry_data['title'],
            content=entry_data['content'],
            tags=entry_data.get('tags')
        )
        
        return note