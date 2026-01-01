# Memory Integration Reference Guide

This guide explains how to use `memory_integration.py` to create memories into the Open Notebook system.

## Table of Contents

- [Basic Usage](#basic-usage)
- [Creating a Single Memory Entry](#creating-a-single-memory-entry)
- [Using the MCP Wrapper](#using-the-mcp-wrapper-recommended)
- [Available Memory Categories and Notebook Mappings](#available-memory-categories-and-notebook-mappings)
- [Batch Migration of Existing Memories](#batch-migration-of-existing-memories)
- [Checking Health Status](#checking-health-status)
- [Example Workflow](#example-workflow)
- [Key Points to Remember](#key-points-to-remember)

## Basic Usage

### Import and Initialize

```python
from memory_integration import MemoryNotebookIntegration

# Initialize with your Open Notebook URL and auth token
integration = MemoryNotebookIntegration(
    open_notebook_url="http://pve.local:8205",
    auth_token="your_auth_token_if_required"
)
```

## Creating a Single Memory Entry

### Step 1: Create Memory Data

```python
memory_data = {
    'id': 'memory-001',
    'name': 'System Maintenance',
    'content': 'Performed routine system maintenance on server infrastructure.',
    'category': 'maintenance',  # This determines which notebook it goes to
    'entityType': 'system',
    'created_at': '2025-12-31T16:35:00.000Z'
}
```

### Step 2: Create Notebook Entry

```python
result = integration.create_notebook_entry_from_memory(memory_data)
print(f"Created notebook entry: {result}")
```

## Using the MCP Wrapper (Recommended)

For complete integration with MCP server functionality:

```python
from mcp_wrapper import MemoryNotebookMCPWrapper

# Initialize the wrapper
wrapper = MemoryNotebookMCPWrapper(
    open_notebook_url="http://pve.local:8205",
    auth_token="your_auth_token_if_required"
)

# Create memory with automatic notebook entry
result = wrapper.create_memory_with_notebook(memory_data)
print(f"Memory and notebook creation result: {result}")
```

## Available Memory Categories and Notebook Mappings

The system automatically maps memory categories to specific notebooks:

| Memory Category | Notebook Name |
|-----------------|---------------|
| `system-updates` | System Updates |
| `MCP` | MCP Server |
| `servers` | Servers |
| `rules` | Rules and Policies |
| `maintenance` | Maintenance Logs |
| `config` | Configuration Changes |
| `issues` | Issue Resolution |
| `default` | General Notes (for any unmatched categories) |

## Batch Migration of Existing Memories

To migrate multiple memories at once:

```python
memories = [
    {
        'id': 'memory-001',
        'name': 'System Update 1',
        'content': 'Updated system packages.',
        'category': 'system-updates'
    },
    {
        'id': 'memory-002', 
        'name': 'Server Maintenance',
        'content': 'Rebooted server for kernel update.',
        'category': 'maintenance'
    }
]

# Migrate all memories (batch_size=10 by default)
stats = integration.batch_migrate_all_memories(memories, batch_size=2)
print(f"Migration stats: {stats}")
```

## Checking Health Status

```python
health = integration.get_health_status()
print(f"Integration health: {health}")
```

## Example Workflow

Here's a complete example workflow:

```python
#!/usr/bin/env python3

from memory_integration import MemoryNotebookIntegration
from datetime import datetime

# Initialize integration
integration = MemoryNotebookIntegration(
    open_notebook_url="http://pve.local:8205",
    auth_token="your_token_here"
)

# Create a system update memory
system_update = {
    'id': f'system-update-{datetime.now().strftime("%Y%m%d")}',
    'name': 'Daily System Update',
    'content': 'Applied security patches and updated system packages.',
    'category': 'system-updates',
    'entityType': 'system',
    'created_at': datetime.now().isoformat()
}

# Create notebook entry from memory
result = integration.create_notebook_entry_from_memory(system_update)

print(f"✅ Successfully created notebook entry!")
print(f"Memory ID: {system_update['id']}")
print(f"Notebook: System Updates")
print(f"Entry ID: {result.get('id')}")
```

## Key Points to Remember

1. **Category Mapping**: The `category` field in your memory data determines which notebook the entry will be created in
2. **Server Availability**: Make sure your Open Notebook instance is running and accessible at the specified URL
3. **Authentication**: Authentication token is optional but recommended for secure instances
4. **Automatic Organization**: The system automatically handles metadata, tags, and notebook organization
5. **Health Monitoring**: Use `get_health_status()` to verify the integration is working properly
6. **Error Handling**: The integration provides comprehensive error handling and status reporting

## Advanced Features

### Recreating Specific Memories

```python
# Recreate a specific memory as notebook entry
result = integration.recreate_memory_as_notebook_entry(memory_data)
```

### Migration Statistics

The migration functions return detailed statistics:

```python
{
    'total': 100,           # Total memories processed
    'success': 98,          # Successfully created entries
    'failed': 2,            # Failed creations
    'errors': [             # Detailed error information
        {
            'memory_id': 'memory-001',
            'error': 'Connection timeout'
        }
    ]
}
```

### Event Processing

The MCP wrapper supports event-based processing:

```python
# Process memory events
result = wrapper.process_memory_event('created', memory_data)
```

## Troubleshooting

1. **Connection Issues**: Verify the Open Notebook URL is correct and the service is running
2. **Authentication Errors**: Check that your auth token is valid
3. **Category Not Found**: Use one of the predefined categories or it will default to "General Notes"
4. **Missing Fields**: Ensure your memory data has at least `id`, `name`, and `content` fields

## API Reference

### MemoryNotebookIntegration Class

#### Constructor
```python
MemoryNotebookIntegration(open_notebook_url: str, auth_token: Optional[str] = None)
```

#### Main Methods

- `create_notebook_entry_from_memory(memory_data: Dict[str, Any]) -> Dict[str, Any]`
- `recreate_memory_as_notebook_entry(memory_data: Dict[str, Any]) -> Dict[str, Any]`
- `migrate_existing_memories(memories: List[Dict[str, Any]]) -> Dict[str, Any]`
- `batch_migrate_all_memories(memories: List[Dict[str, Any]], batch_size: int = 10) -> Dict[str, Any]`
- `get_health_status() -> Dict[str, Any]`
- `get_notebook_structure() -> Dict[str, Any]`

### MemoryNotebookMCPWrapper Class

#### Constructor
```python
MemoryNotebookMCPWrapper(open_notebook_url: str, auth_token: Optional[str] = None)
```

#### Main Methods

- `create_memory_with_notebook(memory_data: Dict[str, Any]) -> Dict[str, Any]`
- `handle_memory_operation(operation: str, memory_data: Optional[Dict[str, Any]] = None, memories: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]`
- `process_memory_event(event_type: str, memory_data: Dict[str, Any]) -> Dict[str, Any]`
- `enable_integration(enabled: bool = True) -> None`
- `is_enabled() -> bool`

This reference guide provides everything you need to integrate memory operations with Open Notebook effectively.