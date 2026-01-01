#!/usr/bin/env python3
"""
Memory Transfer Script

This script transfers memories from various sources to Open Notebook.
It supports JSON files, MCP server responses, and manual memory creation.
"""

import os
import sys
import json
import argparse
from typing import List, Dict, Any, Optional
from datetime import datetime

# Add current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from memory_integration import MemoryNotebookIntegration
from mcp_wrapper import MemoryNotebookMCPWrapper


class MemoryTransferScript:
    """
    Main class for transferring memories to Open Notebook.
    """
    
    def __init__(self, open_notebook_url: str = "http://pve.local:8205",
                 auth_token: Optional[str] = None,
                 debug: bool = False):
        """
        Initialize the memory transfer script.
        
        Args:
            open_notebook_url: URL of Open Notebook instance
            auth_token: Optional authentication token
            debug: Enable debug mode
        """
        self.debug = debug
        self.open_notebook_url = open_notebook_url
        self.auth_token = auth_token
        
        # Initialize integration components
        self.integration = MemoryNotebookIntegration(open_notebook_url, auth_token)
        self.wrapper = MemoryNotebookMCPWrapper(open_notebook_url, auth_token)
        
        if debug:
            print(f"🔧 Memory Transfer Script initialized")
            print(f"📁 Open Notebook URL: {open_notebook_url}")
            print(f"🔐 Auth token: {'provided' if auth_token else 'none'}")
    
    def _log_debug(self, message: str):
        """Log debug messages if debug mode is enabled."""
        if self.debug:
            print(f"📝 DEBUG: {message}")
    
    def _validate_memory_data(self, memory_data: Dict[str, Any]) -> bool:
        """
        Validate memory data structure.
        
        Args:
            memory_data: Memory data to validate
            
        Returns:
            bool: True if valid, False otherwise
        """
        required_fields = ['id', 'name', 'content', 'category']
        
        for field in required_fields:
            if field not in memory_data:
                print(f"❌ Missing required field: {field}")
                return False
        
        return True
    
    def _load_memories_from_json_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Load memories from a JSON file.
        
        Args:
            file_path: Path to JSON file
            
        Returns:
            List of memory dictionaries
            
        Raises:
            Exception: If file cannot be read or parsed
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                
            # Handle both single memory and array of memories
            if isinstance(data, dict):
                # Single memory
                if self._validate_memory_data(data):
                    return [data]
                else:
                    return []
            elif isinstance(data, list):
                # Multiple memories
                valid_memories = []
                for memory in data:
                    if self._validate_memory_data(memory):
                        valid_memories.append(memory)
                    else:
                        print(f"❌ Skipping invalid memory: {memory.get('id', 'unknown')}")
                return valid_memories
            else:
                raise ValueError("Invalid JSON format: expected object or array")
                
        except Exception as e:
            print(f"❌ Error loading JSON file {file_path}: {str(e)}")
            raise
    
    def _generate_sample_memories(self, count: int = 5) -> List[Dict[str, Any]]:
        """
        Generate sample memories for testing.
        
        Args:
            count: Number of sample memories to generate
            
        Returns:
            List of sample memory dictionaries
        """
        categories = ['system-updates', 'MCP', 'servers', 'maintenance', 'config', 'issues']
        sample_memories = []
        
        for i in range(count):
            memory = {
                'id': f'sample-memory-{i:03d}',
                'name': f'Sample Memory {i}',
                'content': f'This is sample memory content {i} for testing purposes.',
                'category': categories[i % len(categories)],
                'entityType': 'test',
                'created_at': datetime.now().isoformat(),
                'metadata': {
                    'source': 'sample_generator',
                    'test_id': i
                }
            }
            sample_memories.append(memory)
        
        return sample_memories
    
    def transfer_single_memory(self, memory_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Transfer a single memory to Open Notebook.
        
        Args:
            memory_data: Memory data to transfer
            
        Returns:
            Result dictionary with transfer status
        """
        if not self._validate_memory_data(memory_data):
            return {
                'success': False,
                'error': 'Invalid memory data',
                'memory_id': memory_data.get('id', 'unknown')
            }
        
        try:
            self._log_debug(f"Transferring memory: {memory_data['id']}")
            
            # Use the wrapper for complete MCP integration
            result = self.wrapper.create_memory_with_notebook(memory_data)
            
            if result['success']:
                print(f"✅ Successfully transferred memory: {memory_data['id']}")
                print(f"   → Notebook: {memory_data.get('category', 'unknown')}")
                print(f"   → Entry ID: {result['notebook'].get('id', 'unknown')}")
            else:
                print(f"❌ Failed to transfer memory: {memory_data['id']}")
                print(f"   → Error: {result.get('error', 'unknown error')}")
            
            return result
            
        except Exception as e:
            print(f"❌ Exception transferring memory {memory_data['id']}: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'memory_id': memory_data.get('id', 'unknown')
            }
    
    def transfer_memories_from_file(self, file_path: str, batch_size: int = 10) -> Dict[str, Any]:
        """
        Transfer memories from a JSON file to Open Notebook.
        
        Args:
            file_path: Path to JSON file containing memories
            batch_size: Number of memories to process per batch
            
        Returns:
            Migration statistics
        """
        try:
            # Load memories from file
            memories = self._load_memories_from_json_file(file_path)
            
            if not memories:
                print(f"⚠️  No valid memories found in file: {file_path}")
                return {
                    'total': 0,
                    'success': 0,
                    'failed': 0,
                    'errors': []
                }
            
            print(f"📁 Loaded {len(memories)} memories from {file_path}")
            
            # Transfer memories in batches
            stats = self.wrapper.batch_migrate_all_memories(memories, batch_size)
            
            # Print summary
            print(f"\n📊 Transfer Summary:")
            print(f"   Total memories: {stats['total']}")
            print(f"   Successfully transferred: {stats['success']}")
            print(f"   Failed transfers: {stats['failed']}")
            
            if stats['failed'] > 0:
                print(f"\n❌ Errors encountered:")
                for error in stats['errors']:
                    print(f"   Memory {error['memory_id']}: {error['error']}")
            
            return stats
            
        except Exception as e:
            print(f"❌ Error transferring memories from file: {str(e)}")
            return {
                'total': 0,
                'success': 0,
                'failed': 1,
                'errors': [{'memory_id': 'file_load', 'error': str(e)}]
            }
    
    def transfer_sample_memories(self, count: int = 5, batch_size: int = 10) -> Dict[str, Any]:
        """
        Transfer sample memories for testing.
        
        Args:
            count: Number of sample memories to transfer
            batch_size: Number of memories to process per batch
            
        Returns:
            Migration statistics
        """
        print(f"🧪 Generating {count} sample memories...")
        
        # Generate sample memories
        memories = self._generate_sample_memories(count)
        
        # Transfer the samples
        return self.transfer_memories_from_file('sample_memories.json', batch_size)
    
    def get_transfer_status(self) -> Dict[str, Any]:
        """
        Get current transfer status and health information.
        
        Returns:
            Status dictionary with health information
        """
        return {
            'integration_health': self.integration.get_health_status(),
            'wrapper_status': self.wrapper.get_health_status(),
            'timestamp': datetime.now().isoformat()
        }
    
    def list_available_categories(self) -> Dict[str, str]:
        """
        List available memory categories and their notebook mappings.
        
        Returns:
            Dictionary of category mappings
        """
        return self.integration.get_notebook_structure()


def main():
    """
    Main entry point for the memory transfer script.
    """
    parser = argparse.ArgumentParser(
        description='Memory Transfer Script - Transfer memories to Open Notebook',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python transfer_memories.py --file memories.json
  python transfer_memories.py --sample 10
  python transfer_memories.py --single '{"id": "test-001", "name": "Test", "content": "Test content", "category": "system-updates"}'
  python transfer_memories.py --status
  python transfer_memories.py --categories
        """
    )
    
    # Add arguments
    parser.add_argument('--file', '-f', help='JSON file containing memories to transfer')
    parser.add_argument('--sample', '-s', type=int, help='Generate and transfer sample memories')
    parser.add_argument('--single', help='Transfer a single memory (JSON string)')
    parser.add_argument('--status', action='store_true', help='Check transfer status and health')
    parser.add_argument('--categories', action='store_true', help='List available memory categories')
    parser.add_argument('--url', default='http://10.1.1.1:8205', help='Open Notebook URL')
    parser.add_argument('--token', help='Authentication token')
    parser.add_argument('--batch-size', type=int, default=10, help='Batch size for transfers')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    # Initialize transfer script
    transfer = MemoryTransferScript(
        open_notebook_url=args.url,
        auth_token=args.token,
        debug=args.debug
    )
    
    print("🚀 Memory Transfer Script")
    print("=" * 50)
    
    try:
        # Handle different command modes
        if args.status:
            # Show transfer status
            status = transfer.get_transfer_status()
            print("🏥 Transfer Status:")
            print(json.dumps(status, indent=2))
            
        elif args.categories:
            # List available categories
            categories = transfer.list_available_categories()
            print("📚 Available Memory Categories:")
            for category, notebook in categories.items():
                print(f"   {category} → {notebook}")
            
        elif args.sample:
            # Transfer sample memories
            stats = transfer.transfer_sample_memories(args.sample, args.batch_size)
            print(f"\n🎯 Sample transfer complete!")
            print(f"   Success rate: {stats['success']}/{stats['total']}")
            
        elif args.single:
            # Transfer single memory
            try:
                memory_data = json.loads(args.single)
                result = transfer.transfer_single_memory(memory_data)
                print(f"\n📝 Single memory transfer result:")
                print(json.dumps(result, indent=2))
            except json.JSONDecodeError as e:
                print(f"❌ Invalid JSON for single memory: {str(e)}")
                return 1
                
        elif args.file:
            # Transfer memories from file
            stats = transfer.transfer_memories_from_file(args.file, args.batch_size)
            print(f"\n📁 File transfer complete!")
            print(f"   Success rate: {stats['success']}/{stats['total']}")
            
        else:
            # Show help if no arguments provided
            parser.print_help()
            return 0
            
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    print(f"\n✅ Memory transfer operation completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())