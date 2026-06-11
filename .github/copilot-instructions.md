# Database MCP Server - Copilot Instructions

## Project Overview

This is a **Model Context Protocol (MCP) server** that wraps a local SQLite database and exposes tools for LLM integration. It enables Claude, ChatGPT, and other AI assistants to query, insert, update, and manage database records.

### Key Features
- SQLite database integration with local file storage
- MCP-compliant tool interface for LLM access
- CRUD operations: Create, Read, Update, Delete records
- Safe SQL query execution (SELECT only)
- Schema discovery and management
- Type-safe parameter handling

## Project Structure

```
mcp-server/
├── src/
│   ├── index.py          # Main MCP server with tool handlers
│   └── database.py       # SQLite database manager
├── examples/
│   └── init_sample_db.py # Sample database initialization
├── .vscode/
│   └── mcp.json         # VS Code MCP configuration
├── pyproject.toml       # Project metadata and dependencies
├── requirements.txt     # Python dependencies
├── README.md            # Main documentation
├── SETUP_GUIDE.md       # Step-by-step setup and usage guide
└── .gitignore          # Git ignore patterns
```

## Technology Stack

- **Language**: Python 3.10+
- **Database**: SQLite (included with Python)
- **Protocol**: Model Context Protocol (MCP)
- **Framework**: Python MCP SDK
- **Package Manager**: pip/setuptools

## MCP Tools Available

### Discovery Tools
- `list_tables()` - Get all tables in the database
- `get_table_schema(table_name)` - Get column information

### Query Tools
- `query_table(table_name, conditions?, limit?)` - Search records
- `execute_sql(query)` - Run custom SELECT queries

### Modification Tools
- `insert_record(table_name, record)` - Add new records
- `update_record(table_name, conditions, new_data)` - Modify records
- `delete_record(table_name, conditions)` - Remove records

### Schema Tools
- `create_table(table_name, columns)` - Create new tables

## Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip package manager
- Virtual environment (recommended)

### Quick Start
```bash
# 1. Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Initialize sample database
python examples/init_sample_db.py

# 4. Start the MCP server
python src/index.py
```

### VS Code Integration
The `.vscode/mcp.json` file is pre-configured. To use:
1. Open VS Code settings (Cmd+,)
2. Search for "MCP Servers"
3. Enable the database-mcp-server
4. Use in Copilot Chat

## Security Considerations

### Implemented Safeguards
✅ Parameterized SQL queries (prevents SQL injection)
✅ Read-only mode for `execute_sql` tool (only SELECT allowed)
✅ Type validation on all inputs
✅ Local database file storage

### Recommended for Production
⚠️ Add authentication/authorization
⚠️ Implement user-based access control
⚠️ Add audit logging
⚠️ Use environment variables for sensitive config
⚠️ Consider database encryption

## Development Workflow

### Code Organization
- **database.py**: Pure database operations, no MCP dependencies
- **index.py**: MCP server implementation and tool handlers
- **examples/**: Sample initialization and usage patterns

### Adding New Tools

1. **Define the tool** in `get_database_tools()`:
```python
Tool(
    name="my_tool",
    description="What it does",
    inputSchema={...}
)
```

2. **Implement handler** in `handle_tool_call()`:
```python
elif name == "my_tool":
    result = db_manager.some_operation(...)
    return [ToolResult(...)]
```

### Testing
- Use `init_sample_db.py` to create test data
- Connect via VS Code Copilot Chat
- Verify tool calls and responses

## Common Use Cases

### 1. Data Analysis
- Claude analyzes local database content
- Generates reports and summaries
- Provides insights from data

### 2. Data Entry
- Claude creates records based on user requests
- Validates and stores information
- Provides confirmation feedback

### 3. Query Assistant
- Natural language to SQL translation
- Complex multi-table queries
- Aggregations and analytics

### 4. Database Management
- Schema creation and modification
- Data cleanup and maintenance
- Backup and restore operations

## Configuration

### Database Location
Default: `local.db` in current working directory

To change:
```python
# src/index.py
db_manager = DatabaseManager("path/to/database.db")
```

### Logging Level
```python
# src/index.py
logging.basicConfig(level=logging.DEBUG)  # For verbose output
```

### MCP Connection
```json
// .vscode/mcp.json
{
  "servers": {
    "database-mcp-server": {
      "type": "stdio",
      "command": "python",
      "args": ["src/index.py"]
    }
  }
}
```

## Troubleshooting

### Module Import Errors
```
ModuleNotFoundError: No module named 'mcp'
→ Run: pip install -r requirements.txt
```

### Database Locked
```
sqlite3.OperationalError: database is locked
→ Ensure only one server instance
→ Check for stray Python processes
→ Restart server
```

### Connection Issues
```
Error: Cannot connect to server
→ Verify server is running: python src/index.py
→ Check .vscode/mcp.json configuration
→ Restart VS Code
```

## Performance Notes

### Query Optimization
- Use `conditions` parameter to filter before retrieval
- Limit results with `limit` parameter
- Use `execute_sql` for complex joins

### Database Size
- SQLite is optimal for databases < 100GB
- For larger databases, consider PostgreSQL
- Add indexing for frequently queried columns

## References

- [MCP Documentation](https://modelcontextprotocol.io/)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Setup Guide](./SETUP_GUIDE.md)
- [Main README](./README.md)

## Contributing Guidelines

1. Follow PEP 8 style guide
2. Add docstrings to all functions
3. Include type hints
4. Test with sample data
5. Update documentation

## License

MIT License - See LICENSE file for details

---

**Last Updated**: June 2026
**Version**: 1.0.0
**Status**: Production Ready
