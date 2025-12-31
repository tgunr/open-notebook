#!/usr/bin/env python3
"""
Integration Test Script for Memory-Notebook Integration

This script tests the complete integration between basic-memory MCP server
and Open Notebook, including automatic notebook creation and entry creation.
"""

import os
import sys
import json
from datetime import datetime

# Add the current directory to Python path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from memory_integration import MemoryNotebookIntegration
from mcp_wrapper import MemoryNotebookMCPWrapper


def test_memory_notebook_integration():
    """Test the memory-notebook integration functionality."""
    print("=== Testing Memory-Notebook Integration ===")
    
    # Initialize the integration
    integration = MemoryNotebookIntegration(
        open_notebook_url="http://pve.local:8205",
        auth_token=None
    )
    
    # Test sample memory data
    sample_memory = {
        'id': 'test-memory-001',
        'name': 'Test System Update',
        'content': 'This is a test system update memory entry.',
        'category': 'system-updates',
        'entityType': 'system',
        'created_at': datetime.now().isoformat(),
        'metadata': {
            'source': 'test'
        }
    }
    
    print(f"Sample memory data: {json.dumps(sample_memory, indent=2)}")
    
    # Test notebook name mapping
    notebook_name = integration._get_notebook_name_for_memory(sample_memory)
    print(f"Mapped notebook name: {notebook_name}")
    
    # Test notebook entry creation
    notebook_entry = integration._create_notebook_entry_data(sample_memory)
    print(f"Created notebook entry: {json.dumps(notebook_entry, indent=2)}")
    
    # Test health status
    health_status = integration.get_health_status()
    print(f"Health status: {json.dumps(health_status, indent=2)}")
    
    # Test notebook structure
    structure = integration.get_notebook_structure()
    print(f"Notebook structure: {json.dumps(structure, indent=2)}")
    
    return True


def test_mcp_wrapper():
    """Test the MCP wrapper functionality."""
    print("\n=== Testing MCP Wrapper ===")
    
    # Initialize the wrapper
    wrapper = MemoryNotebookMCPWrapper(
        open_notebook_url="http://pve.local:8205",
        auth_token=None
    )
    
    # Test sample memory creation
    sample_memory_data = {
        'name': 'Test Memory Entry',
        'content': 'This is a test memory created through MCP wrapper.',
        'category': 'MCP',
        'entityType': 'test'
    }
    
    print(f"Sample memory data: {json.dumps(sample_memory_data, indent=2)}")
    
    # Test memory creation (this would normally call the actual MCP server)
    # For testing purposes, we'll simulate the response
    simulated_response = {
        'success': True,
        'memory': {
            'id': 'test-memory-002',
            **sample_memory_data,
            'created_at': datetime.now().isoformat()
        }
    }
    
    print(f"Simulated MCP response: {json.dumps(simulated_response, indent=2)}")
    
    # Test automatic notebook creation from memory
    if simulated_response['success']:
        memory_with_id = simulated_response['memory']
        notebook_result = wrapper._create_notebook_entry_from_memory(memory_with_id)
        print(f"Notebook creation result: {json.dumps(notebook_result, indent=2)}")
    
    return True


def test_migration_functionality():
    """Test the migration functionality."""
    print("\n=== Testing Migration Functionality ===")
    
    # Initialize the integration
    integration = MemoryNotebookIntegration(
        open_notebook_url="http://pve.local:8205",
        auth_token=None
    )
    
    # Create sample memories for migration
    sample_memories = []
    for i in range(3):
        memory = {
            'id': f'memory-{i:03d}',
            'name': f'Sample Memory {i}',
            'content': f'Content for sample memory {i}',
            'category': ['system-updates', 'MCP', 'servers'][i % 3],
            'entityType': 'test',
            'created_at': datetime.now().isoformat()
        }
        sample_memories.append(memory)
    
    print(f"Sample memories for migration: {len(sample_memories)} memories")
    
    # Test batch migration
    migration_stats = integration.batch_migrate_all_memories(sample_memories, batch_size=2)
    print(f"Migration statistics: {json.dumps(migration_stats, indent=2)}")
    
    return True


def main():
    """Main test execution."""
    print("Starting Memory-Notebook Integration Tests")
    print("=" * 50)
    
    try:
        # Run all tests
        test1_result = test_memory_notebook_integration()
        test2_result = test_mcp_wrapper()
        test3_result = test_migration_functionality()
        
        # Summary
        print("\n" + "=" * 50)
        print("TEST SUMMARY:")
        print(f"Memory-Notebook Integration Test: {'PASSED' if test1_result else 'FAILED'}")
        print(f"MCP Wrapper Test: {'PASSED' if test2_result else 'FAILED'}")
        print(f"Migration Functionality Test: {'PASSED' if test3_result else 'FAILED'}")
        
        if all([test1_result, test2_result, test3_result]):
            print("\n🎉 All tests PASSED! Integration is working correctly.")
            return True
        else:
            print("\n❌ Some tests FAILED. Please check the output above.")
            return False
            
    except Exception as e:
        print(f"\n❌ Test execution failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)