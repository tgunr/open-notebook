# Memory-Notebook Integration

This integration connects the basic-memory MCP server with Open Notebook, automatically creating notebooks and entries for all memory operations.

## Overview

The Memory-Notebook Integration provides seamless synchronization between the basic-memory MCP server and Open Notebook. When memories are created or updated in the MCP server, corresponding notebooks and entries are automatically created in Open Notebook at `http://pve.local:8205`.

## Features

- **Automatic Notebook Creation**: Creates notebooks based on memory categories (system-updates, MCP, servers, rules, etc.)
- **Automatic Entry Creation**: Creates notebook entries for each memory operation
- **Batch Migration**: Migrate existing memories to notebooks
- **Error Handling**: Robust error handling for API failures
- **Configuration**: Flexible configuration for URL and authentication

## Architecture

```mermaid
graph TD
    A[Basic-Memory MCP Server] -->|Memory Operations| B[MemoryNotebookMCPWrapper]
    B -->|Create/Update Memories| C[MemoryNotebookIntegration]
    C -->|Create Notebooks| D[Open Notebook API]
    C -->|Create Entries| D
    D -->|Store Data| E[Open Notebook @ pve.local:8205]
```

## Installation

1. Ensure you have Python 3.8+ installed
2. Install required dependencies:

```bash
pip install requests python-dotenv
```

## Configuration

Create a `.env` file in the project root:

```env
OPEN_NOTEBOOK_URL=http://pve.local:8205
OPEN_NOTEBOOK_AUTH_TOKEN=your_auth_token_here
```

## Usage

### Basic Usage

```python
from memory_integration import MemoryNotebookIntegration

# Initialize the integration
integration = MemoryNotebookIntegration()

# Create a notebook entry from memory
memory_data = {
    'id': 'memory-001',
    'name': 'System Update',
    'content': 'Updated system configuration',
    'category': 'system-updates',
    'entityType': 'system'
}

result = integration.create_notebook_entry_from_memory(memory_data)
print(f"Notebook entry created: {result}")
```

### Using the MCP Wrapper

```python
from mcp_wrapper import MemoryNotebookMCPWrapper

# Initialize the wrapper
wrapper = MemoryNotebookMCPWrapper()

# Create a memory (automatically creates notebook entry)
memory_result = wrapper.create_memory({
    'name': 'New MCP Memory',
    'content': 'This is a test memory',
    'category': 'MCP',
    'entityType': 'test'
})

print(f"Memory and notebook created: {memory_result}")
```

### Batch Migration

```python
# Migrate all existing memories to notebooks
migration_stats = integration.batch_migrate_all_memories()
print(f"Migration complete: {migration_stats}")
```

## API Reference

### MemoryNotebookIntegration

#### `create_notebook_entry_from_memory(memory_data)`
Creates a notebook entry from memory data.

**Parameters:**
- `memory_data` (dict): Memory data containing id, name, content, category, etc.

**Returns:**
- `dict`: Result containing success status and notebook entry details

#### `batch_migrate_all_memories(batch_size=10)`
Migrates all existing memories to notebooks.

**Parameters:**
- `batch_size` (int): Number of memories to process per batch (default: 10)

**Returns:**
- `dict`: Migration statistics including success/failure counts

### MemoryNotebookMCPWrapper

#### `create_memory(memory_data)`
Creates a memory and automatically creates corresponding notebook entry.

**Parameters:**
- `memory_data` (dict): Memory data to create

**Returns:**
- `dict`: Result containing memory and notebook creation status

## Notebook Structure

The integration automatically maps memory categories to notebook names:

- `system-updates` → `System Updates`
- `MCP` → `MCP Server`
- `servers` → `Servers`
- `rules` → `Rules`
- `maintenance` → `Maintenance`
- `config` → `Configuration`
- `issues` → `Issues`
- `updates` → `Updates`

## Error Handling

The integration includes comprehensive error handling:

- **API Connection Errors**: Retries failed API calls
- **Authentication Errors**: Handles invalid authentication tokens
- **Data Validation**: Validates memory data before processing
- **Rate Limiting**: Handles API rate limits gracefully

## Testing

Run the integration tests:

```bash
python test_integration.py
```

## Development

### Project Structure

```
src/ai/open-notebook/
├── client.py              # Open Notebook API client
├── memory_integration.py  # Core integration logic
├── mcp_wrapper.py         # MCP server wrapper
├── test_integration.py    # Integration tests
├── startup.sh             # Startup script
└── README.md              # Documentation
```

### Running Tests

```bash
# Run all tests
python test_integration.py

# Run specific test
python -m pytest test_integration.py::test_memory_notebook_integration
```

## Troubleshooting

### Common Issues

**Connection Errors**:
- Ensure Open Notebook is running at `http://pve.local:8205`
- Check network connectivity
- Verify authentication token

**Authentication Errors**:
- Check `.env` file for correct `OPEN_NOTEBOOK_AUTH_TOKEN`
- Ensure token has proper permissions

**Data Validation Errors**:
- Ensure memory data contains required fields (id, name, content, category)
- Check for invalid characters in memory content

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to your branch
5. Create a pull request

## License

This project is licensed under the MIT License.

## Support

For support, please open an issue on the GitHub repository or contact the maintainers.

## Changelog

### 1.0.0
- Initial release
- Basic memory-notebook integration
- MCP wrapper implementation
- Batch migration functionality

### 1.1.0
- Improved error handling
- Better configuration management
- Enhanced documentation
- Additional test coverage