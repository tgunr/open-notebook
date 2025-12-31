#!/usr/bin/env python3
"""
Open Notebook API Client

A Python client for interacting with the Open Notebook REST API.
Handles notebook and note creation, retrieval, and management.
"""

import requests
import json
from typing import Optional, Dict, Any, List
from urllib.parse import urljoin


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
        self.session = requests.Session()
        
        # Set headers
        self.session.headers.update({
            'Content-Type': 'application/json',
            'Accept': 'application/json'
        })
        
        if self.auth_token:
            self.session.headers.update({
                'Authorization': f'Bearer {self.auth_token}'
            })
    
    def _make_request(self, method: str, endpoint: str, **kwargs) -> Any:
        """
        Make an HTTP request to the Open Notebook API.
        
        Args:
            method: HTTP method (GET, POST, PUT, DELETE)
            endpoint: API endpoint path
            **kwargs: Additional arguments for requests
            
        Returns:
            Parsed JSON response
            
        Raises:
            Exception: If request fails
        """
        url = urljoin(f"{self.base_url}/api/", endpoint)
        
        try:
            response = self.session.request(method, url, **kwargs)
            response.raise_for_status()
            
            # Return JSON if available, otherwise return text
            try:
                return response.json()
            except ValueError:
                return response.text
                
        except requests.exceptions.RequestException as e:
            raise Exception(f"Open Notebook API request failed: {str(e)}")
    
    def create_notebook(self, name: str, description: str = "") -> Dict[str, Any]:
        """
        Create a new notebook.
        
        Args:
            name: Name of the notebook
            description: Optional description
            
        Returns:
            Created notebook data
        """
        data = {
            "name": name,
            "description": description
        }
        
        return self._make_request('POST', 'notebooks', json=data)
    
    def get_notebooks(self) -> List[Dict[str, Any]]:
        """
        Get all notebooks.
        
        Returns:
            List of notebooks
        """
        return self._make_request('GET', 'notebooks')
    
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
                   tags: Optional[List[str]] = None) -> Dict[str, Any]:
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
        data = {
            "notebook_id": notebook_id,
            "title": title,
            "content": content
        }
        
        if tags:
            data["tags"] = tags
            
        return self._make_request('POST', 'notes', json=data)
    
    def get_notes(self, notebook_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Get notes, optionally filtered by notebook.
        
        Args:
            notebook_id: Optional notebook ID to filter by
            
        Returns:
            List of notes
        """
        params = {}
        if notebook_id:
            params['notebook_id'] = notebook_id
            
        return self._make_request('GET', 'notes', params=params)
    
    def search_notes(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        """
        Search notes using vector search.
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching notes
        """
        params = {
            'query': query,
            'limit': limit
        }
        
        return self._make_request('GET', 'notes/search', params=params)
    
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