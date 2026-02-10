# Aruba Central MCP Server

Model Context Protocol (MCP) server for Aruba Central network management.

## 📁 Implementation

The MCP server implementation is located in:

```
src/aruba-central/
```

## 📖 Documentation

For complete documentation, setup instructions, and usage examples, see:

**[src/aruba-central/README.md](src/aruba-central/README.md)**

## 🚀 Quick Start

```bash
cd src/aruba-central
cp .env.example .env
# Edit .env with your Aruba Central credentials
make dev
make run
```

## 🛠️ Features

- ✅ 9 MCP tools for Aruba Central API
- ✅ OAuth2 authentication with auto-refresh
- ✅ Async HTTP client with retry logic
- ✅ Comprehensive test suite
- ✅ Production-ready architecture

## 📚 Available Tools

- `get_access_points` - List APs
- `get_switches` - List switches
- `get_gateways` - List gateways
- `get_clients` - List connected clients
- `get_sites` - List sites
- `get_groups` - List device groups
- `get_alerts` - List alerts
- `get_networks` - List SSIDs/networks
- `get_device_health` - Get AP health metrics

## 📄 License

MIT License - see LICENSE file for details
