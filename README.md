# AI Dev Environment Manager

**aidev** — unified CLI platform to manage all AI coding assistants and your development toolchain.

```bash
aidev doctor          # Check health of all AI tools
aidev repair          # Auto-fix common issues
aidev backup create   # Snapshot your environment
aidev provider list   # See installed AI providers
```

## Why?

You use Claude Code, DeepSeek, GLM, MCP servers, hooks, Apple Watch bridge, Xcode, HarmonyOS... and each has its own config, auth, and update mechanism. **aidev** is the single control plane for all of them.

## Quick Start

```bash
pip install aidev
aidev init
aidev doctor
```

## Architecture

7 layers: CLI → Command → Service → Provider → Platform → Infrastructure, with EventBus as the nervous system.

- **Plugin-first**: Every AI provider, platform bridge, and checker is a plugin via Python entry points.
- **Safe by default**: Auto-rollback before every mutation. Dry-run on all destructive commands.
- **Zero-core-change extensibility**: Add OpenAI, Gemini, or any provider without touching core code.

See [docs/architecture.md](docs/architecture.md) for the full design.

## Commands

| Command | Description |
|---|---|
| `init` | Bootstrap a new AI dev environment |
| `doctor` | Run health checks across all components |
| `repair` | Auto-repair broken configurations |
| `status` | Show current environment state |
| `backup` | Backup and restore environment state |
| `rollback` | Rollback to previous state |
| `update` | Update components |
| `provider` | Manage AI providers |
| `mcp` | Manage MCP servers |
| `plugin` | Manage plugins |
| `hook` | Manage hooks |
| `config` | Manage aidev configuration |
| `watch` | Manage watch bridges |
| `agent` | Manage agents |
| `skill` | Manage skills |
| `sync` | Cross-device sync |

## Requirements

- Python 3.11+
- macOS or Linux

## Development

```bash
git clone ...
cd ai-dev-manager
pip install -e ".[dev]"
pytest
```

## License

MIT
