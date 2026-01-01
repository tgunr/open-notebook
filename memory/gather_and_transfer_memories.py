#!/usr/bin/env python3
"""
Comprehensive Memory Gathering and Transfer Script

This script gathers memories from multiple sources and transfers them to Open Notebook.
It supports JSON files, directories of JSON files, and provides duplicate prevention.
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


class MemoryGatherer:
    """
    Class for gathering memories from various sources.
    """
    
    def __init__(self, debug: bool = False):
        self.debug = debug
        
    def _log_debug(self, message: str):
        """Log debug messages if debug mode is enabled."""
        if self.debug:
            print(f"📝 DEBUG: {message}")
    
    def _convert_markdown_to_memory(self, file_path: str, content: str) -> Dict[str, Any]:
        """
        Convert Markdown knowledge base article to memory format.
        
        Args:
            file_path: Path to the Markdown file
            content: Content of the Markdown file
            
        Returns:
            Memory dictionary in proper format
        """
        import re
        from datetime import datetime
        
        # Extract metadata from Markdown frontmatter
        title = "Untitled Memory"
        category = "knowledge-base"
        memory_id = os.path.basename(file_path).replace('.md', '').replace(' ', '-').lower()
        
        # Try to extract title from frontmatter
        frontmatter_match = re.search(r'---(.*?)---', content, re.DOTALL)
        if frontmatter_match:
            frontmatter = frontmatter_match.group(1)
            title_match = re.search(r'title:\s*(.+)', frontmatter)
            if title_match:
                title = title_match.group(1).strip()
            
            # Try to extract category from frontmatter or content
            category_match = re.search(r'Category:\s*(.+)', content)
            if category_match:
                category = category_match.group(1).strip().lower().replace(' ', '-')
        
        # Clean up content by removing frontmatter
        content_clean = re.sub(r'---.*?---', '', content, flags=re.DOTALL).strip()
        
        # Create memory structure
        memory = {
            'id': f"kb-{memory_id}",
            'name': title,
            'content': content_clean,
            'category': category,
            'entityType': 'knowledge-base',
            'created_at': datetime.now().isoformat(),
            'metadata': {
                'source': 'markdown-conversion',
                'original_file': os.path.basename(file_path),
                'format': 'markdown',
                'converted_at': datetime.now().isoformat()
            }
        }
        
        return memory
    
    def gather_memories_from_file(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Gather memories from a single file (JSON or Markdown).
        
        Args:
            file_path: Path to file (JSON or Markdown)
            
        Returns:
            List of memory dictionaries
        """
        try:
            if file_path.endswith('.json'):
                # Handle JSON files
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                memories = []
                if isinstance(data, dict):
                    # Single memory
                    memories.append(data)
                elif isinstance(data, list):
                    # Multiple memories
                    memories.extend(data)
                else:
                    print(f"❌ Invalid JSON format in {file_path}")
                    return []
                    
                print(f"📁 Gathered {len(memories)} memories from {file_path}")
                return memories
                
            elif file_path.endswith('.md'):
                # Handle Markdown files
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                    
                memory = self._convert_markdown_to_memory(file_path, content)
                print(f"📁 Converted Markdown to memory from {file_path}")
                return [memory]
                
            else:
                print(f"⚠️  Unsupported file type: {file_path} (only .json and .md supported)")
                return []
                
        except Exception as e:
            print(f"❌ Error reading {file_path}: {str(e)}")
            return []
    
    def gather_memories_from_directory(self, directory_path: str) -> List[Dict[str, Any]]:
        """
        Gather memories from all JSON and Markdown files in a directory.
        
        Args:
            directory_path: Path to directory containing memory files
            
        Returns:
            List of memory dictionaries
        """
        all_memories = []
        
        if not os.path.isdir(directory_path):
            print(f"❌ Directory not found: {directory_path}")
            return []
            
        # Look for both JSON and Markdown files
        memory_files = [f for f in os.listdir(directory_path) if f.endswith('.json') or f.endswith('.md')]
        
        if not memory_files:
            print(f"⚠️  No memory files (.json or .md) found in {directory_path}")
            return []
            
        print(f"📂 Scanning directory {directory_path} for memory files...")
        print(f"   Found {len(memory_files)} memory files to process")
        
        for memory_file in memory_files:
            file_path = os.path.join(directory_path, memory_file)
            memories = self.gather_memories_from_file(file_path)
            all_memories.extend(memories)
            
        print(f"📊 Total memories gathered from directory: {len(all_memories)}")
        return all_memories
    
    def gather_memories_from_mcp_server(self, server_url: str = "http://localhost:8205") -> List[Dict[str, Any]]:
        """
        Gather memories from an MCP server (placeholder for future implementation).
        
        Args:
            server_url: URL of MCP server
            
        Returns:
            List of memory dictionaries
        """
        print(f"🌐 MCP Server integration (placeholder): {server_url}")
        print("   Note: MCP server integration will be implemented in future versions")
        return []


class MemoryTransferManager:
    """
    Class for managing the complete memory transfer process.
    """
    
    def __init__(self, open_notebook_url: str = "http://localhost:5055", 
                 auth_token: Optional[str] = None, debug: bool = False):
        """
        Initialize the memory transfer manager.
        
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
        self.gatherer = MemoryGatherer(debug)
        
        if debug:
            print(f"🔧 Memory Transfer Manager initialized")
            print(f"📁 Open Notebook URL: {open_notebook_url}")
            print(f"🔐 Auth token: {'provided' if auth_token else 'none'}")
    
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
                print(f"❌ Missing required field '{field}' in memory: {memory_data.get('id', 'unknown')}")
                return False
                
        return True
    
    def transfer_memories(self, memories: List[Dict[str, Any]], batch_size: int = 10) -> Dict[str, Any]:
        """
        Transfer a list of memories to Open Notebook.
        
        Args:
            memories: List of memory dictionaries
            batch_size: Number of memories to process per batch
            
        Returns:
            Transfer statistics
        """
        # Filter out invalid memories
        valid_memories = [m for m in memories if self._validate_memory_data(m)]
        invalid_count = len(memories) - len(valid_memories)
        
        if invalid_count > 0:
            print(f"⚠️  Skipped {invalid_count} invalid memories")
            
        if not valid_memories:
            print("❌ No valid memories to transfer")
            return {
                'total': 0,
                'valid': 0,
                'invalid': invalid_count,
                'success': 0,
                'failed': 0,
                'skipped_duplicates': 0,
                'errors': []
            }
            
        print(f"📋 Preparing to transfer {len(valid_memories)} valid memories...")
        
        # Use the integration's batch migration which already has duplicate prevention
        stats = self.integration.batch_migrate_all_memories(valid_memories, batch_size)
        
        # Enhance stats with our additional information
        stats['total'] = len(memories)
        stats['valid'] = len(valid_memories)
        stats['invalid'] = invalid_count
        
        return stats
    
    def get_transfer_summary(self, stats: Dict[str, Any]) -> str:
        """
        Generate a human-readable summary of the transfer operation.
        
        Args:
            stats: Transfer statistics
            
        Returns:
            Formatted summary string
        """
        summary = []
        summary.append("📊 Memory Transfer Summary:")
        summary.append(f"   Total memories processed: {stats['total']}")
        summary.append(f"   Valid memories: {stats['valid']}")
        summary.append(f"   Invalid memories: {stats['invalid']}")
        summary.append(f"   Successfully transferred: {stats['success']}")
        summary.append(f"   Skipped duplicates: {stats.get('skipped_duplicates', 0)}")
        summary.append(f"   Failed transfers: {stats['failed']}")
        
        if stats['failed'] > 0:
            summary.append("\n❌ Errors encountered:")
            for error in stats['errors']:
                summary.append(f"   • Memory {error['memory_id']}: {error['error']}")
        
        return "\n".join(summary)


def main():
    """
    Main entry point for the memory gathering and transfer script.
    """
    parser = argparse.ArgumentParser(
        description='Memory Gathering and Transfer Script - Collect memories from various sources and transfer to Open Notebook',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python gather_and_transfer_memories.py --file memories.json
  python gather_and_transfer_memories.py --directory memory_files/
  python gather_and_transfer_memories.py --file memories.json --directory memory_files/
  python gather_and_transfer_memories.py --url http://localhost:5055 --batch-size 20
        """
    )
    
    # Add arguments
    parser.add_argument('--file', '-f', help='JSON file containing memories to transfer')
    parser.add_argument('--directory', '-d', help='Directory containing JSON memory files')
    parser.add_argument('--mcp-server', help='MCP server URL for memory gathering (future feature)')
    parser.add_argument('--url', default='http://localhost:5055', help='Open Notebook URL')
    parser.add_argument('--token', help='Authentication token')
    parser.add_argument('--batch-size', type=int, default=10, help='Batch size for transfers')
    parser.add_argument('--debug', action='store_true', help='Enable debug mode')
    
    args = parser.parse_args()
    
    # Initialize transfer manager
    transfer_manager = MemoryTransferManager(
        open_notebook_url=args.url,
        auth_token=args.token,
        debug=args.debug
    )
    
    print("🚀 Memory Gathering and Transfer Script")
    print("=" * 50)
    
    # Gather memories from all specified sources
    all_memories = []
    
    try:
        # Gather from file if specified
        if args.file:
            memories = transfer_manager.gatherer.gather_memories_from_file(args.file)
            all_memories.extend(memories)
            
        # Gather from directory if specified
        if args.directory:
            memories = transfer_manager.gatherer.gather_memories_from_directory(args.directory)
            all_memories.extend(memories)
            
        # Gather from MCP server if specified (future feature)
        if args.mcp_server:
            memories = transfer_manager.gatherer.gather_memories_from_mcp_server(args.mcp_server)
            all_memories.extend(memories)
            
        # Check if we have any memories to transfer
        if not all_memories:
            print("❌ No memories found from any source")
            print("   Please specify --file, --directory, or --mcp-server")
            return 1
            
        print(f"📚 Total memories gathered: {len(all_memories)}")
        
        # Transfer the gathered memories
        stats = transfer_manager.transfer_memories(all_memories, args.batch_size)
        
        # Display summary
        print("\n" + transfer_manager.get_transfer_summary(stats))
        
    except Exception as e:
        print(f"\n❌ Fatal error: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    print(f"\n✅ Memory gathering and transfer operation completed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())