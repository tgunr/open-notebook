# Memory Transfer Script

This script transfers memories from various sources to Open Notebook. It supports JSON files, MCP server responses, and manual memory creation.

## Features

- **Multiple Input Sources**: Transfer memories from JSON files, generate samples, or create single memories
- **Batch Processing**: Process memories in configurable batch sizes
- **Validation**: Automatic validation of memory data structure
- **Error Handling**: Comprehensive error handling and reporting
- **Status Monitoring**: Check integration health and transfer status
- **Category Support**: Full support for all memory categories and notebook mappings

## Installation

No additional installation required beyond the main memory integration dependencies:

```bash
pip install requests python-dotenv
```

## Usage

### Basic Command Structure

```bash
python transfer_memories.py [OPTIONS]
```

### Command Options

| Option | Description | Example |
|--------|-------------|---------|
| `--file, -f` | Transfer memories from JSON file | `--file memories.json` |
| `--sample, -s` | Generate and transfer sample memories | `--sample 10` |
| `--single` | Transfer a single memory (JSON string) | `--single '{"id": "test", ...}'` |
| `--status` | Check transfer status and health | `--status` |
| `--categories` | List available memory categories | `--categories` |
| `--url` | Open Notebook URL (default: http://pve.local:8205) | `--url http://localhost:8205` |
| `--token` | Authentication token | `--token your_token_here` |
| `--batch-size` | Batch size for transfers (default: 10) | `--batch-size 5` |
| `--debug` | Enable debug mode | `--debug` |

### Examples

#### 1. Transfer memories from a JSON file

```bash
python transfer_memories.py --file sample_memories.json
```

#### 2. Generate and transfer sample memories

```bash
python transfer_memories.py --sample 5
```

#### 3. Transfer a single memory

```bash
python transfer_memories.py --single '{
    "id": "test-memory-001",
    "name": "Test Memory",
    "content": "This is a test memory entry.",
    "category": "system-updates",
    "entityType": "test"
}'
```

#### 4. Check transfer status

```bash
python transfer_memories.py --status
```

#### 5. List available categories

```bash
python transfer_memories.py --categories
```

#### 6. Transfer with custom settings

```bash
python transfer_memories.py \
    --file memories.json \
    --url http://localhost:8205 \
    --token your_auth_token \
    --batch-size 20 \
    --debug
```

## Memory Data Format

The script expects memory data in the following format:

### Required Fields

```json
{
    "id": "unique-memory-id",
    "name": "Memory Name",
    "content": "Memory content goes here",
    "category": "memory-category"
}
```

### Optional Fields

```json
{
    "entityType": "entity-type",
    "created_at": "2025-01-01T00:00:00.000Z",
    "metadata": {
        "source": "memory-source",
        "priority": "high",
        "status": "completed",
        "additional_info": "any value"
    }
}
```

### Supported Categories

The following memory categories are supported and map to specific notebooks:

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

## Sample Memory File

A sample memory file is provided at [`sample_memories.json`](memory/sample_memories.json) that demonstrates the expected format.

## Output and Reporting

The script provides detailed output during transfer operations:

- **Progress Reporting**: Shows transfer progress and batch processing
- **Success/Failure Counts**: Detailed statistics on successful and failed transfers
- **Error Details**: Specific error messages for failed transfers
- **Summary Reports**: Final summary with success rates

### Example Output

```
🚀 Memory Transfer Script
==================================================
📁 Loaded 5 memories from sample_memories.json

📊 Transfer Summary:
   Total memories: 5
   Successfully transferred: 5
   Failed transfers: 0

✅ Memory transfer operation completed!
```

## Error Handling

The script handles various error conditions:

- **Invalid JSON**: Reports JSON parsing errors with line numbers
- **Missing Fields**: Validates required fields and reports missing ones
- **Connection Issues**: Handles API connection problems gracefully
- **Authentication Errors**: Reports authentication failures clearly
- **Data Validation**: Ensures memory data meets requirements

## Advanced Usage

### Batch Processing

For large memory collections, use batch processing:

```bash
python transfer_memories.py --file large_memories.json --batch-size 50
```

### Debug Mode

Enable debug mode for detailed logging:

```bash
python transfer_memories.py --file memories.json --debug
```

### Custom Server Configuration

Connect to different Open Notebook instances:

```bash
python transfer_memories.py --file memories.json --url http://production-server:8205
```

## Integration with MCP Server

The transfer script uses the MemoryNotebookMCPWrapper for complete MCP server integration. This ensures that:

- Memories are properly formatted for MCP server compatibility
- Notebook entries are created with correct metadata
- All MCP server features are supported
- Error handling follows MCP server conventions

## Troubleshooting

### Common Issues

**Connection Errors**:
- Verify Open Notebook is running at the specified URL
- Check network connectivity and firewall settings
- Test with `curl http://pve.local:8205/api/notebooks`

**Authentication Errors**:
- Ensure the authentication token is correct
- Check token permissions and expiration
- Test authentication with a simple API call

**JSON Format Errors**:
- Validate JSON using `python -m json.tool your_file.json`
- Ensure all required fields are present
- Check for proper JSON syntax

**Category Not Found**:
- Use one of the predefined categories
- Check category spelling and case
- Use `--categories` to list available options

## Development

### Testing

Run the integration tests to verify functionality:

```bash
python test_integration.py
```

### Extending

The script can be extended to support additional input sources:

- Database connections
- CSV file imports
- Direct MCP server API integration
- Webhook-based memory creation

### Contributing

Contributions are welcome! Please follow the main project's contribution guidelines.

## License

This script is licensed under the MIT License as part of the Open Notebook project.