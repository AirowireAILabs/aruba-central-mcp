# Aruba Central MCP Server

A comprehensive Model Context Protocol (MCP) server for Aruba Central network management, enabling LLM clients (like Claude, GitHub Copilot, etc.) to interact with the Aruba Central API for managing and monitoring network infrastructure.

## Overview

This MCP server provides a standardized interface for AI assistants to:
- **Monitor network devices**: Access points, switches, gateways
- **View client connections**: Track connected wireless and wired clients
- **Manage sites and groups**: Organize network infrastructure
- **Monitor alerts**: Track network health and issues
- **Access health metrics**: Get device performance data
- **View networks**: List SSIDs and network configurations

## Features

- ✅ **9 MCP Tools** for comprehensive Aruba Central API coverage
- ✅ **OAuth2 Authentication** with automatic token refresh
- ✅ **Async HTTP Client** with retry logic and rate limiting
- ✅ **Static & Dynamic Tool Discovery** modes
- ✅ **MCP Protocol Compliant** logging (stderr only)
- ✅ **Comprehensive Test Suite** (unit + integration tests)
- ✅ **Type-Safe** with Pydantic models
- ✅ **Production Ready** with graceful shutdown handling

## Architecture

The server follows a modular, per-service pattern inspired by the [HewlettPackard/gl-mcp](https://github.com/HewlettPackard/gl-mcp) repository:

```
src/aruba-central/
├── __main__.py              # Entry point
├── _version.py              # Version info
├── pyproject.toml           # Dependencies
├── auth/                    # OAuth2 authentication
├── config/                  # Settings and logging
├── models/                  # Data models
├── server/                  # MCP server core
├── tools/                   # MCP tools
│   └── implementations/     # 9 API endpoint tools
├── utils/                   # HTTP client
└── tests/                   # Test suite
```

## Prerequisites

- **Python 3.10+**
- **Aruba Central Account** with API access
- **OAuth2 Credentials**: client_id, client_secret, customer_id

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/AirowireAILabs/aruba-central-mcp.git
cd aruba-central-mcp/src/aruba-central
```

### 2. Install dependencies

```bash
# Production installation
make install

# Development installation (includes test tools)
make dev
```

## Configuration

### Environment Variables

Create a `.env` file in the `src/aruba-central/` directory:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Required - Aruba Central API Credentials
ARUBA_CENTRAL_BASE_URL=https://apigw-prod2.central.arubanetworks.com
ARUBA_CENTRAL_CLIENT_ID=your_client_id_here
ARUBA_CENTRAL_CLIENT_SECRET=your_client_secret_here
ARUBA_CENTRAL_CUSTOMER_ID=your_customer_id_here

# Optional - Server Configuration
MCP_TOOL_MODE=static                    # static or dynamic
LOG_LEVEL=INFO                          # DEBUG, INFO, WARNING, ERROR, CRITICAL
HTTP_TIMEOUT=30                         # Request timeout in seconds
HTTP_RETRIES=3                          # Number of retry attempts
ARUBA_CENTRAL_LOG_LEVEL=ERROR          # Aruba-specific log level
ARUBA_CENTRAL_FILE_LOGGING=false       # Enable file logging
```

### Getting Aruba Central API Credentials

1. Log in to [Aruba Central](https://central.arubanetworks.com)
2. Navigate to **Account Home** → **API Gateway** → **System Apps & Tokens**
3. Create a new API client application
4. Note your `client_id`, `client_secret`, and `customer_id`

## Running the Server

### Standalone Mode

```bash
# Using make
make run

# Or using Python directly
python -m aruba-central

# Or from the parent directory
cd /path/to/aruba-central-mcp
python src/aruba-central
```

### With MCP Client (Claude Desktop, etc.)

Add to your MCP client configuration (e.g., `claude_desktop_config.json`):

```json
{
  "mcpServers": {
    "aruba-central": {
      "command": "python",
      "args": ["-m", "aruba-central"],
      "cwd": "/path/to/aruba-central-mcp/src/aruba-central",
      "env": {
        "ARUBA_CENTRAL_CLIENT_ID": "your_client_id",
        "ARUBA_CENTRAL_CLIENT_SECRET": "your_client_secret",
        "ARUBA_CENTRAL_CUSTOMER_ID": "your_customer_id"
      }
    }
  }
}
```

## Available MCP Tools

| Tool Name | Description | Key Parameters |
|-----------|-------------|----------------|
| `get_access_points` | List access points | group, label, site, status, limit, offset |
| `get_switches` | List switches | group, site, status, limit, offset |
| `get_gateways` | List gateways | group, site, limit, offset |
| `get_clients` | List connected clients | network, band, limit, offset |
| `get_sites` | List sites | limit, offset |
| `get_groups` | List device groups | limit, offset |
| `get_alerts` | List alerts | severity, limit, offset |
| `get_networks` | List SSIDs/networks | limit, offset |
| `get_device_health` | Get AP health metrics | group, site, limit, offset |

### Example Usage (via LLM Client)

```
User: "Show me all access points in the Seattle office"
Assistant: [Calls get_access_points with site="Seattle"]

User: "What are the critical alerts?"
Assistant: [Calls get_alerts with severity="critical"]

User: "List all connected clients on the Guest network"
Assistant: [Calls get_clients with network="Guest"]
```

## Development

### Code Quality

```bash
# Format code
make format

# Lint code
make lint

# Run all checks
make format lint
```

### Testing

```bash
# Run all tests
make test

# Run unit tests only
make test-unit

# Run integration tests (requires credentials)
make test-integration
pytest tests/integration/ -m integration
```

### Adding New Tools

1. **Create tool file**: `tools/implementations/get_example.py`

```python
from typing import Any, Dict, List
from tools.base import BaseTool

class GetExampleTool(BaseTool):
    @property
    def name(self) -> str:
        return "get_example"
    
    @property
    def description(self) -> str:
        return "Example tool description"
    
    @property
    def input_schema(self) -> Dict[str, Any]:
        return {
            "type": "object",
            "properties": {
                "param1": {"type": "string", "description": "..."}
            }
        }
    
    async def execute(self, arguments: Dict[str, Any]) -> List[Dict[str, Any]]:
        try:
            response = await self.http_client.get("/api/endpoint", params=arguments)
            return self.format_success(response.get("data", []))
        except Exception as e:
            return self.format_error(str(e))
```

2. **Register in static mode**: Add import to `tools/registry.py`

```python
from tools.implementations.get_example import GetExampleTool

def _get_static_tools():
    return [
        # ... existing tools ...
        GetExampleTool,
    ]
```

3. **Test your tool**: Create `tests/unit/test_example_tool.py`

### Tool Modes

**Static Mode** (default): Tools are explicitly imported for faster startup
**Dynamic Mode**: Tools are auto-discovered from `implementations/` directory

Set via `MCP_TOOL_MODE` environment variable.

## API Endpoints Reference

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/monitoring/v2/aps` | GET | List access points |
| `/monitoring/v1/switches` | GET | List switches |
| `/monitoring/v1/gateways` | GET | List gateways |
| `/monitoring/v1/clients` | GET | List clients |
| `/central/v2/sites` | GET | List sites |
| `/configuration/v2/groups` | GET | List groups |
| `/central/v1/alerts` | GET | List alerts |
| `/monitoring/v2/networks` | GET | List networks |
| `/monitoring/v1/ap_health` | GET | Get AP health |

## Logging

The server uses [loguru](https://github.com/Delgan/loguru) for logging:

- **stdout**: Reserved for MCP JSON-RPC protocol (DO NOT write logs here)
- **stderr**: All application logs (default)
- **file** (optional): `~/.hpe/mcp-logs/aruba-central/aruba-central-mcp.log`

Enable file logging:
```bash
export ARUBA_CENTRAL_FILE_LOGGING=true
```

## Troubleshooting

### Authentication Errors

```
Error: 401 Unauthorized
```

**Solution**: Verify your credentials in `.env` file:
- `ARUBA_CENTRAL_CLIENT_ID`
- `ARUBA_CENTRAL_CLIENT_SECRET`
- `ARUBA_CENTRAL_CUSTOMER_ID`

### Rate Limiting

```
Error: 429 Too Many Requests
```

**Solution**: The server automatically retries with exponential backoff. Adjust retry settings:
```bash
export HTTP_RETRIES=5
```

### Connection Timeout

```
Error: Request timeout
```

**Solution**: Increase timeout:
```bash
export HTTP_TIMEOUT=60
```

### Tool Not Found

```
Error: Unknown tool: get_example
```

**Solution**: 
- Verify tool is imported in `tools/registry.py` (static mode)
- Or check tool file is in `tools/implementations/` (dynamic mode)
- Restart the server after adding new tools

## Security

- ✅ Credentials stored in environment variables (never in code)
- ✅ OAuth2 token auto-refresh with expiry buffer
- ✅ HTTPS-only API communication
- ✅ No sensitive data logged at INFO level
- ⚠️ Keep `.env` file secure and add to `.gitignore`

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests (`make test`)
5. Format and lint (`make format lint`)
6. Commit your changes (`git commit -m 'Add amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

## License

MIT License - see LICENSE file for details

## Support

- **Issues**: [GitHub Issues](https://github.com/AirowireAILabs/aruba-central-mcp/issues)
- **Documentation**: [Aruba Central API Docs](https://developer.arubanetworks.com/aruba-central)
- **MCP Protocol**: [Model Context Protocol](https://modelcontextprotocol.io/)

## Acknowledgments

Architecture inspired by [HewlettPackard/gl-mcp](https://github.com/HewlettPackard/gl-mcp)
