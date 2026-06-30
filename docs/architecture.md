# AI Development Environment Manager

# Architecture Design Document

> **Document Version**: v1.0
> **Author**: Staff Software Architect
> **Date**: 2026-06-29
> **Status**: Approved

---

## 1. Project Positioning

### One-Line Definition

**AI Development Environment Manager** is a unified, extensible CLI platform that manages the lifecycle of all AI coding assistants, their integrations, and the surrounding development toolchain across heterogeneous environments.

### Problem It Solves

Today, a developer using multiple AI coding tools faces a fragmented landscape:

| Tool | Management Burden |
|---|---|
| Claude Code | OAuth tokens, MCP servers, hooks, CLAUDE.md, settings |
| DeepSeek | API keys, model selection, rate limits, local proxy |
| GLM | API keys, regional endpoints, model variants |
| Apple Watch Bridge | WCSession, watchOS app signing, companion provisioning |
| Xcode | DerivedData bloat, simulator state, xcpretty logs |
| HarmonyOS | DevEco Studio paths, hdc daemon, signing keystores |
| MCP Servers | Process lifecycle, port conflicts, version drift |
| Hooks | Shell vs Python, per-project config, ordering bugs |
| Agents / Skills | Duplicated across tools, no unified catalog |

Each tool has its own config format, its own auth mechanism, its own update cadence. The developer becomes the integration layer — with shell scripts, dotfiles, and prayer. There is no single place to:

- Check the health of ALL components (`doctor`)
- Rollback a broken update across ALL tools (`rollback`)
- See which model is active, where, and why (`status`)
- Add a new AI provider without rewriting half the tooling (`provider add`)

### Why It Exists

Because the AI-assisted development environment is becoming the operating system of software engineering. And operating systems need a kernel.

This project is that kernel.

---

## 2. Overall Architecture

```
                                ┌──────────────────────────────┐
                                │           USER               │
                                └─────────────┬────────────────┘
                                              │
                                ┌─────────────▼────────────────┐
                                │        CLI  (Typer)          │
                                │   aidev doctor|repair|...    │
                                └─────────────┬────────────────┘
                                              │
                                ┌─────────────▼────────────────┐
                                │      COMMAND  LAYER          │
                                │   ┌──────────────────────┐   │
                                │   │  Command Dispatcher   │   │
                                │   │  Middleware Pipeline   │   │
                                │   │  (auth, log, metrics)  │   │
                                │   └──────────┬───────────┘   │
                                └──────────────┼───────────────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │              SERVICE  LAYER                         │
                    │  ┌──────────┐ ┌──────────┐ ┌──────────────────┐    │
                    │  │  Doctor  │ │  Backup  │ │  UpdateManager   │    │
                    │  │  Service │ │  Service │ │  Service         │    │
                    │  └────┬─────┘ └────┬─────┘ └───────┬──────────┘    │
                    │       │            │               │               │
                    │  ┌────┴────────────┴───────────────┴─────┐         │
                    │  │            EVENT  BUS                  │         │
                    │  │  (pre_check, post_repair, on_error...) │         │
                    │  └────┬────────────┬───────────────┬──────┘         │
                    └───────┼────────────┼───────────────┼────────────────┘
                            │            │               │
                    ┌───────┴────────────┴───────────────┴────────────────┐
                    │              PROVIDER  LAYER                        │
                    │  ┌─────────────────────────────────────────────┐   │
                    │  │            Provider Registry                 │   │
                    │  │  (entry-point discovery + plugin loading)    │   │
                    │  └─────┬───────────┬───────────┬───────────────┘   │
                    │        │           │           │                    │
                    │  ┌─────▼──┐  ┌─────▼──┐  ┌─────▼──────────┐       │
                    │  │ Claude │  │DeepSeek│  │  GLM Provider  │  ...  │
                    │  │Provider│  │Provider│  │                │       │
                    │  └─────┬──┘  └─────┬──┘  └─────┬──────────┘       │
                    └────────┼───────────┼───────────┼──────────────────┘
                             │           │           │
                    ┌────────┴───────────┴───────────┴──────────────────┐
                    │              PLATFORM  LAYER                       │
                    │  ┌─────────┐ ┌──────────┐ ┌──────────────────┐    │
                    │  │  watchOS │  │  Xcode   │ │   HarmonyOS      │    │
                    │  │  Bridge  │  │  Bridge  │ │   Bridge         │    │
                    │  └────┬────┘ └────┬─────┘ └───────┬──────────┘    │
                    └───────┼──────────┼───────────────┼────────────────┘
                            │          │               │
                    ┌───────┴──────────┴───────────────┴────────────────┐
                    │              INFRASTRUCTURE                        │
                    │  ┌──────────┐ ┌───────────┐ ┌───────────────┐    │
                    │  │  Storage │ │  Network  │ │  SystemInfo   │    │
                    │  │ (JSON/   │ │  Checker  │ │  (shell, env, │    │
                    │  │  SQLite) │ │           │ │   process)    │    │
                    │  └──────────┘ └───────────┘ └───────────────┘    │
                    └──────────────────────────────────────────────────┘
```

### Layer Responsibilities

| Layer | Responsibility | Must NOT |
|---|---|---|
| **CLI** | Parse args, format output, exit codes | Contain business logic |
| **Command** | Dispatch, middleware, context assembly | Know about specific providers |
| **Service** | Business logic, orchestration, transactions | Import provider modules directly |
| **Provider** | AI service integration, capability declaration | Depend on other providers |
| **Platform** | OS/toolchain integration | Depend on AI providers |
| **Infrastructure** | Storage, network, OS primitives | Know about the domain |

---

## 3. Module Design

### 3.1 Module Map

```
┌─────────────────────────────────────────────────────────────┐
│                        aidev                                │
├───────────────┬───────────────┬───────────────┬─────────────┤
│   aidev.cli   │ aidev.commands│ aidev.services │ aidev.core  │
│               │               │               │             │
│ - app.py      │ - doctor.py   │ - doctor.py   │ - objects   │
│ - formatters  │ - repair.py   │ - backup.py   │ - interfaces│
│ - completions │ - update.py   │ - repair.py   │ - events    │
│               │ - backup.py   │ - sync.py     │ - registry  │
│               │ - watch.py    │ - update.py   │ - exceptions│
│               │ - mcp.py      │ - mcp.py      │             │
│               │ - provider.py │ - provider.py │             │
│               │ - config.py   │ - config.py   │             │
│               │ - plugin.py   │ - plugin.py   │             │
│               │ - status.py   │ - status.py   │             │
│               │ - hook.py     │ - hook.py     │             │
│               │ - agent.py    │ - agent.py    │             │
│               │ - skill.py    │ - skill.py    │             │
│               │ - init.py     │ - init.py     │             │
│               │ - rollback.py │ - rollback.py │             │
├───────────────┼───────────────┼───────────────┼─────────────┤
│aidev.providers│aidev.platforms│aidev.plugins  │aidev.storage│
│               │               │               │             │
│ - base.py     │ - base.py     │ - base.py     │ - repo.py   │
│ - claude/     │ - apple/      │ - loader.py   │ - models.py │
│ - deepseek/   │ - xcode/      │ - validator.py│ - migrations│
│ - glm/        │ - harmonyos/  │               │             │
├───────────────┼───────────────┼───────────────┼─────────────┤
│aidev.mcp      │ aidev.hooks   │ aidev.utils   │             │
│               │               │               │             │
│ - server.py   │ - manager.py  │ - shell.py    │             │
│ - registry.py │ - executor.py │ - network.py  │             │
│ - manifest.py │ - templates/  │ - system.py   │             │
└───────────────┴───────────────┴───────────────┴─────────────┘
```

### 3.2 Module Responsibilities

| Module | Responsibility |
|---|---|
| `aidev.cli` | CLI entry point, arg parsing (Typer), output formatting (JSON/table/rich), shell completion |
| `aidev.commands` | Each file = one command group. Thin: parse args → call service → format result |
| `aidev.services` | Business logic. Each service orchestrates providers, platforms, and infrastructure |
| `aidev.core` | Domain objects, abstract interfaces, event bus, provider registry, exceptions |
| `aidev.providers` | AI provider implementations. One sub-package per provider. All implement `AIProvider` |
| `aidev.platforms` | Platform bridge implementations. One sub-package per platform. All implement `PlatformBridge` |
| `aidev.plugins` | Plugin discovery, loading, lifecycle, validation, dependency resolution |
| `aidev.storage` | Persistence layer. Repository pattern. Backends: JSON file, SQLite. Schema migration |
| `aidev.mcp` | MCP server lifecycle: discover, start, stop, health-check, port management |
| `aidev.hooks` | Hook management: discover, validate, execute, order, rollback |
| `aidev.utils` | Shared utilities: shell execution, network check, system info, logging |

### 3.3 Communication Rules

```
✓ ALLOWED:
  Command → Service                          (direct call)
  Service → Provider (via Registry)         (interface call)
  Service → Platform (via Registry)          (interface call)
  Service → Storage (via Repository)         (interface call)
  Provider → Storage (via Repository)        (interface call)
  Any → EventBus                             (publish)
  Any → EventBus                             (subscribe)

✗ FORBIDDEN:
  Command → Provider (direct)               MUST go through Service
  Provider → Provider                        MUST NOT know each other
  Platform → Provider                        Platforms don't touch AI
  CLI → Storage (direct)                     MUST go through Service
  Service → Service (circular)               Use EventBus for cross-cutting
  Provider → CLI                             NEVER import CLI layer
```

### 3.4 Dependency Direction

```
CLI ──→ Commands ──→ Services ──→ Core (interfaces)
                                      ↑
                        Providers ────┤ (implement interfaces)
                        Platforms ────┤
                        Plugins ──────┤
                        Storage ──────┘

All arrows point DOWN. Nothing in a lower layer imports from a higher layer.
Core defines interfaces. Providers/Platforms/Plugins implement them.
This is classic Dependency Inversion.
```

---

## 4. Project Directory

```
ai-dev-manager/
│
├── src/
│   └── aidev/
│       ├── __init__.py
│       │
│       ├── cli/
│       │   ├── __init__.py
│       │   ├── app.py                    # Typer app, entry point
│       │   ├── formatters/
│       │   │   ├── __init__.py
│       │   │   ├── table.py              # Rich table formatter
│       │   │   ├── jsonl.py              # JSON Lines output
│       │   │   └── diagnostic.py         # Doctor output format
│       │   └── completions/
│       │       ├── __init__.py
│       │       ├── bash.py
│       │       ├── zsh.py
│       │       └── fish.py
│       │
│       ├── commands/
│       │   ├── __init__.py
│       │   ├── doctor.py
│       │   ├── repair.py
│       │   ├── update.py
│       │   ├── rollback.py
│       │   ├── backup.py
│       │   ├── watch.py
│       │   ├── mcp.py
│       │   ├── provider.py
│       │   ├── config.py
│       │   ├── plugin.py
│       │   ├── status.py
│       │   ├── hook.py
│       │   ├── agent.py
│       │   ├── skill.py
│       │   ├── init.py
│       │   └── sync.py
│       │
│       ├── services/
│       │   ├── __init__.py
│       │   ├── doctor.py                 # Health check orchestration
│       │   ├── repair.py                 # Auto-repair orchestration
│       │   ├── backup.py                 # Backup / restore logic
│       │   ├── update.py                 # Update manager (self + providers)
│       │   ├── rollback.py               # Rollback to snapshots
│       │   ├── sync.py                   # Cross-device sync
│       │   ├── mcp.py                    # MCP server lifecycle
│       │   ├── provider.py               # Provider lifecycle
│       │   ├── config.py                 # Config read/write/validate
│       │   ├── plugin.py                 # Plugin lifecycle
│       │   ├── status.py                 # Environment status snapshot
│       │   ├── hook.py                   # Hook lifecycle
│       │   ├── agent.py                  # Agent management
│       │   ├── skill.py                  # Skill management
│       │   ├── init.py                   # Environment bootstrap
│       │   └── watch.py                  # Watch bridge service
│       │
│       ├── core/
│       │   ├── __init__.py
│       │   ├── objects.py                # Domain objects (dataclasses)
│       │   ├── interfaces.py             # ABCs: AIProvider, PlatformBridge, Plugin, Checker
│       │   ├── events.py                 # Event types, EventBus implementation
│       │   ├── registry.py              # ProviderRegistry, PluginRegistry
│       │   ├── exceptions.py            # All custom exceptions
│       │   ├── results.py               # Result types (Ok/Err, HealthReport, etc.)
│       │   └── enums.py                  # Status, Severity, Capability enums
│       │
│       ├── providers/
│       │   ├── __init__.py
│       │   ├── base.py                   # AIProvider ABC
│       │   ├── claude/
│       │   │   ├── __init__.py
│       │   │   ├── provider.py           # ClaudeProvider implementation
│       │   │   ├── checker.py            # Claude-specific health checks
│       │   │   ├── config.py             # Claude-specific config schema
│       │   │   └── constants.py          # Endpoints, defaults
│       │   ├── deepseek/
│       │   │   ├── __init__.py
│       │   │   ├── provider.py
│       │   │   ├── checker.py
│       │   │   ├── config.py
│       │   │   └── constants.py
│       │   ├── glm/
│       │   │   ├── __init__.py
│       │   │   ├── provider.py
│       │   │   ├── checker.py
│       │   │   ├── config.py
│       │   │   └── constants.py
│       │   ├── openai/
│       │   │   └── ...
│       │   ├── gemini/
│       │   │   └── ...
│       │   └── minimax/
│       │       └── ...
│       │
│       ├── platforms/
│       │   ├── __init__.py
│       │   ├── base.py                   # PlatformBridge ABC
│       │   ├── apple/
│       │   │   ├── __init__.py
│       │   │   ├── watch_bridge.py       # Apple Watch WCSession bridge
│       │   │   ├── xcode_bridge.py       # Xcode integration
│       │   │   ├── checker.py            # watchOS / Xcode health checks
│       │   │   └── constants.py
│       │   └── harmonyos/
│       │       ├── __init__.py
│       │       ├── bridge.py
│       │       ├── checker.py
│       │       └── constants.py
│       │
│       ├── plugins/
│       │   ├── __init__.py
│       │   ├── base.py                   # Plugin ABC
│       │   ├── loader.py                 # Entry-point discovery, import
│       │   ├── validator.py              # Version check, dependency check
│       │   ├── lifecycle.py              # Install / uninstall / enable / disable
│       │   └── manifest.py               # Plugin manifest schema
│       │
│       ├── mcp/
│       │   ├── __init__.py
│       │   ├── server.py                 # MCPServer domain object + process management
│       │   ├── registry.py              # Discover installed MCP servers
│       │   ├── manifest.py              # mcp.json / .mcp.json schema
│       │   └── templates/               # Built-in MCP server templates
│       │       ├── filesystem.json
│       │       ├── github.json
│       │       └── postgres.json
│       │
│       ├── hooks/
│       │   ├── __init__.py
│       │   ├── manager.py               # Hook lifecycle: register, execute, rollback
│       │   ├── executor.py              # Run hooks in order, capture output
│       │   └── templates/               # Built-in hook templates
│       │       ├── pre-commit.py
│       │       └── post-checkout.py
│       │
│       ├── storage/
│       │   ├── __init__.py
│       │   ├── repository.py            # Generic Repository ABC + implementations
│       │   ├── models.py                # Storage models (if SQLite)
│       │   ├── migrations/              # Schema migrations
│       │   │   └── ...
│       │   └── backends/
│       │       ├── json_file.py          # JSON file backend
│       │       └── sqlite.py            # SQLite backend
│       │
│       └── utils/
│           ├── __init__.py
│           ├── shell.py                  # Subprocess wrapper, shell detection
│           ├── network.py               # HTTP check, connectivity probe
│           ├── system.py                # OS detection, path resolution
│           ├── version.py               # Semantic version comparison
│           └── logging.py               # Structured logging setup
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py                       # Shared fixtures
│   ├── unit/
│   │   ├── test_objects.py
│   │   ├── test_registry.py
│   │   ├── test_event_bus.py
│   │   ├── providers/
│   │   │   ├── test_claude.py
│   │   │   ├── test_deepseek.py
│   │   │   └── test_glm.py
│   │   └── ...
│   ├── integration/
│   │   ├── test_doctor_e2e.py
│   │   ├── test_backup_restore.py
│   │   └── ...
│   └── fixtures/
│       ├── sample_configs/
│       └── mock_providers/
│
├── docs/
│   ├── architecture.md                   # This document
│   ├── commands.md                       # CLI reference
│   ├── provider-guide.md                 # How to write a provider
│   ├── plugin-guide.md                   # How to write a plugin
│   ├── contributing.md
│   └── changelog.md
│
├── scripts/
│   ├── install.sh
│   ├── uninstall.sh
│   └── dev-setup.sh
│
├── pyproject.toml
├── README.md
├── LICENSE
├── CHANGELOG.md
└── .gitignore
```

---

## 5. Command Design

### 5.1 Command Tree (full)

```
aidev
├── init                 # Bootstrap a new AI dev environment
│   ├── --force          #   Overwrite existing config
│   └── --from <path>    #   Initialize from existing config
│
├── doctor               # Run full health check
│   ├── --provider <p>   #   Check only one provider
│   ├── --platform <p>   #   Check only one platform
│   ├── --json           #   Output as JSON
│   ├── --fix            #   Auto-fix issues (delegate to repair)
│   └── --watch          #   Continuous monitoring mode
│
├── repair               # Auto-repair broken configurations
│   ├── --dry-run        #   Show what would be fixed
│   ├── --interactive    #   Confirm each fix
│   └── --all            #   Repair everything possible
│
├── status               # Show current environment state
│   ├── --provider <p>   #   Show one provider status
│   ├── --json           #   Output as JSON
│   └── --watch          #   Live status updates
│
├── backup               # Backup current state
│   ├── create           #   Create a new backup
│   │   ├── --full       #     Full backup (configs + data)
│   │   ├── --config-only#     Only config files
│   │   └── --output <d> #     Output directory
│   ├── list             #   List all backups
│   ├── restore <id>     #   Restore from a backup
│   │   └── --force      #     Overwrite current state
│   └── diff <a> <b>     #   Diff two backups
│
├── rollback             # Rollback to previous state
│   ├── list             #   List rollback points
│   ├── to <point>       #   Rollback to specific point
│   └── undo             #   Undo last operation
│
├── update               # Update components
│   ├── self             #   Update aidev itself
│   │   └── --version <v>#     Specific version
│   ├── provider <name>  #   Update a provider
│   │   └── --all        #     All providers
│   ├── plugin <name>    #   Update a plugin
│   ├── mcp <name>       #   Update an MCP server
│   └── check            #   Check for available updates
│
├── provider             # Manage AI providers
│   ├── list             #   List installed providers
│   ├── add <name>       #   Install a provider
│   │   └── --version <v>#     Specific version
│   ├── remove <name>    #   Uninstall a provider
│   ├── enable <name>    #   Enable a provider
│   ├── disable <name>   #   Disable a provider
│   ├── info <name>      #   Show provider details
│   └── config <name>    #   Configure a provider
│       ├── get <key>    #     Get config value
│       └── set <k> <v>  #     Set config value
│
├── mcp                  # Manage MCP servers
│   ├── list             #   List MCP servers
│   ├── add <name>       #   Add an MCP server
│   │   └── --from <tpl> #     From template
│   ├── remove <name>    #   Remove an MCP server
│   ├── start <name>     #   Start an MCP server
│   ├── stop <name>      #   Stop an MCP server
│   ├── restart <name>   #   Restart an MCP server
│   ├── logs <name>      #   Show MCP server logs
│   └── templates        #   List available templates
│
├── plugin               # Manage plugins
│   ├── list             #   List installed plugins
│   ├── install <name>   #   Install a plugin
│   │   └── --path <p>   #     From local path
│   ├── uninstall <name> #   Uninstall a plugin
│   ├── enable <name>    #   Enable a plugin
│   ├── disable <name>   #   Disable a plugin
│   └── search <query>   #   Search available plugins
│
├── hook                 # Manage hooks
│   ├── list             #   List all hooks
│   ├── add <event>      #   Add a hook
│   │   └── --script <p> #     Script path
│   ├── remove <id>      #   Remove a hook
│   ├── enable <id>      #   Enable a hook
│   ├── disable <id>     #   Disable a hook
│   └── run <event>      #   Manual trigger hooks
│
├── agent                # Manage agents
│   ├── list             #   List registered agents
│   ├── info <name>      #   Agent details
│   └── config <name>    #   Configure agent
│
├── skill                # Manage skills
│   ├── list             #   List registered skills
│   ├── info <name>      #   Skill details
│   ├── install <name>   #   Install a skill
│   └── uninstall <name> #   Uninstall a skill
│
├── config               # Manage aidev configuration
│   ├── show             #   Show current config
│   │   └── --effective  #     Merged (defaults + user + project)
│   ├── get <key>        #   Get config value
│   ├── set <key> <val>  #   Set config value
│   ├── unset <key>      #   Remove config value
│   ├── edit             #   Open config in editor
│   └── validate         #   Validate config
│
├── watch                # Manage watch bridges
│   ├── status           #   Watch connection status
│   ├── pair             #   Pair with Apple Watch
│   ├── unpair           #   Unpair Apple Watch
│   ├── install          #   Install watchOS companion
│   └── logs             #   Watch bridge logs
│
├── sync                 # Cross-device sync
│   ├── push             #   Push config to another device
│   ├── pull             #   Pull config from another device
│   └── status           #   Sync status
│
└── --version            # Show version
└── --help               # Show help
```

### 5.2 Command Responsibility Summary

| Command | Responsibility |
|---|---|
| `init` | Bootstrap: create config dirs, write defaults, detect existing tools, first-run wizard |
| `doctor` | Run all health checkers, aggregate into HealthReport, display diagnostic table |
| `repair` | Take HealthReport, execute repair strategies, verify after repair |
| `status` | Snapshot current state of all components (version, running, configured, healthy) |
| `backup` | Create timestamped snapshots of all config/state, compress, store |
| `rollback` | Restore previous state from rollback points (created automatically before mutations) |
| `update` | Check for updates (self, providers, plugins, MCP), download, verify, install |
| `provider` | Lifecycle of AI providers: add, remove, enable, disable, configure |
| `mcp` | Lifecycle of MCP servers: add, remove, start, stop, restart, logs |
| `plugin` | Lifecycle of plugins: install, uninstall, enable, disable, search |
| `hook` | Lifecycle of hooks: register scripts on events, manage ordering, manual trigger |
| `agent` | Inspect and configure registered agents across providers |
| `skill` | Manage skill catalog across providers |
| `config` | Read/write hierarchical config (defaults → user → project → env) |
| `watch` | Manage Apple Watch bridge: pairing, companion app, status |
| `sync` | Cross-device configuration sync (push/pull between machines) |

---

## 6. Core Object Design

### 6.1 Domain Objects

```
┌──────────────────────────────────────────────────────────────┐
│                       DOMAIN  MODEL                          │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  Environment                                                  │
│  ├── id: str                                                 │
│  ├── name: str              # "mbp-2024", "linux-server"     │
│  ├── created_at: datetime                                    │
│  ├── providers: list[ProviderInfo]                            │
│  ├── platforms: list[PlatformInfo]                            │
│  ├── plugins: list[PluginInfo]                                │
│  └── config_path: Path                                       │
│                                                              │
│  ProviderInfo                   # Lightweight, for listing    │
│  ├── name: str                 # "claude", "deepseek"        │
│  ├── version: str                                             │
│  ├── enabled: bool                                            │
│  ├── status: ProviderStatus    # healthy | degraded | down   │
│  └── config_schema: dict                                      │
│                                                              │
│  PlatformInfo                                                 │
│  ├── name: str                 # "apple-watch", "xcode"      │
│  ├── version: str                                             │
│  ├── connected: bool                                          │
│  └── status: PlatformStatus                                   │
│                                                              │
│  HealthReport                                                 │
│  ├── timestamp: datetime                                      │
│  ├── overall: Severity        # ok | warning | error | fatal │
│  ├── checks: list[CheckResult]                                │
│  └── summary: str                                             │
│                                                              │
│  CheckResult                                                  │
│  ├── checker_name: str                                        │
│  ├── component: str           # provider/platform/plugin name│
│  ├── severity: Severity                                       │
│  ├── passed: bool                                             │
│  ├── message: str                                             │
│  ├── suggestion: str | None   # Human-readable fix hint      │
│  └── repairable: bool         # Can `repair` fix this?       │
│                                                              │
│  Backup                                                       │
│  ├── id: str                  # UUID                         │
│  ├── timestamp: datetime                                      │
│  ├── type: BackupType         # full | config_only           │
│  ├── path: Path                                               │
│  ├── size_bytes: int                                          │
│  ├── checksum: str                                            │
│  └── metadata: dict            # What was backed up           │
│                                                              │
│  RollbackPoint                                                │
│  ├── id: str                                                 │
│  ├── timestamp: datetime                                      │
│  ├── operation: str           # What triggered this snapshot │
│  ├── snapshot: Backup         # Embedded backup              │
│  └── reverted: bool           # Was this point used?         │
│                                                              │
│  ConfigNode                                                   │
│  ├── path: str                # "providers.claude.api_key"   │
│  ├── value: Any                                              │
│  ├── source: ConfigSource     # default | user | project |env│
│  └── schema_type: str                                        │
│                                                              │
│  MCPServer                                                    │
│  ├── name: str                                               │
│  ├── command: str                                             │
│  ├── args: list[str]                                         │
│  ├── env: dict[str, str]                                     │
│  ├── port: int | None                                        │
│  ├── pid: int | None                                         │
│  ├── status: MCPStatus       # stopped | running | error     │
│  └── auto_start: bool                                        │
│                                                              │
│  Hook                                                         │
│  ├── id: str                                                 │
│  ├── event: str               # "pre_check", "post_update"   │
│  ├── script_path: Path                                       │
│  ├── enabled: bool                                            │
│  ├── priority: int            # Execution order              │
│  └── timeout_seconds: int                                     │
│                                                              │
│  Event (on EventBus)                                          │
│  ├── type: str                # "provider.added", etc.       │
│  ├── payload: dict                                           │
│  ├── timestamp: datetime                                      │
│  └── source: str              # Which component fired it     │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 6.2 Core Interfaces (ABCs)

```
┌──────────────────────────────────────────────────────────────┐
│                     CORE  INTERFACES                          │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  AIProvider (ABC)                                            │
│  ├── name: str              (class attribute)                │
│  ├── display_name: str      (class attribute)                │
│  ├── version: str           (class attribute)                │
│  ├── capabilities: list[Capability] (class attribute)        │
│  │                                                           │
│  ├── check_health() → list[CheckResult]                      │
│  ├── get_config_schema() → dict                              │
│  ├── validate_config(config: dict) → list[ValidationError]   │
│  ├── install() → Result                                      │
│  ├── uninstall() → Result                                    │
│  ├── update(version: str | None) → UpdateResult              │
│  ├── get_status() → ProviderStatus                           │
│  └── get_cli_path() → Path | None                            │
│                                                              │
│  PlatformBridge (ABC)                                        │
│  ├── name: str                                               │
│  ├── check_health() → list[CheckResult]                      │
│  ├── connect() → Result                                      │
│  ├── disconnect() → Result                                   │
│  ├── get_status() → PlatformStatus                           │
│  └── get_capabilities() → list[PlatformCapability]           │
│                                                              │
│  Plugin (ABC)                                                │
│  ├── name: str                                               │
│  ├── version: str                                            │
│  ├── dependencies: list[PluginDependency]                    │
│  ├── on_load() → None                                        │
│  ├── on_unload() → None                                      │
│  ├── on_enable() → None                                      │
│  └── on_disable() → None                                     │
│                                                              │
│  Checker (ABC)                                               │
│  ├── name: str                                               │
│  ├── check() → CheckResult                                   │
│  └── can_repair(result: CheckResult) → bool                  │
│                                                              │
│  Repairer (ABC)                                              │
│  ├── name: str                                               │
│  ├── repair(result: CheckResult) → RepairResult              │
│  └── dry_run(result: CheckResult) → list[str]                │
│                                                              │
│  Repository[T] (ABC, Generic)                                │
│  ├── get(id: str) → T | None                                 │
│  ├── list(filters: dict) → list[T]                           │
│  ├── save(entity: T) → None                                  │
│  ├── delete(id: str) → None                                  │
│  └── exists(id: str) → bool                                  │
│                                                              │
└──────────────────────────────────────────────────────────────┘
```

### 6.3 Key Enums

```
Severity:        OK | WARNING | ERROR | FATAL
ProviderStatus:  HEALTHY | DEGRADED | DOWN | NOT_INSTALLED
PlatformStatus:  CONNECTED | DISCONNECTED | PAIRING | ERROR
MCPStatus:       STOPPED | STARTING | RUNNING | ERROR | UNKNOWN
BackupType:      FULL | CONFIG_ONLY
ConfigSource:    DEFAULT | USER | PROJECT | ENV
Capability:      CHAT | CODE_GEN | CODE_REVIEW | AGENT | MCP_CLIENT | SKILL
PlatformCapability: BUILD | DEPLOY | PREVIEW | DEBUG | PROFILE
```

---

## 7. Plugin Architecture

### 7.1 Design Principles

1. **Discovery, not registration**: Plugins are discovered via Python entry points. No central plugin list to maintain.
2. **Isolation**: Each plugin runs in its own namespace. Plugin A cannot import Plugin B.
3. **Version awareness**: Plugins declare compatibility with the core framework version.
4. **Lifecycle**: Every plugin has `on_load → on_enable → on_disable → on_unload`.
5. **Dependencies**: Plugins can declare dependencies on other plugins. The loader resolves the DAG.

### 7.2 Plugin Discovery Flow

```
Startup
  │
  ▼
Scan entry_points group "aidev.plugins"
  │
  ▼
For each entry point:
  ├── Load module (importlib.metadata)
  ├── Validate Plugin ABC implementation
  ├── Check version compatibility (plugin.min_framework ≤ core.version)
  ├── Check dependency DAG (no cycles)
  └── Resolve load order (topological sort)
  │
  ▼
For each plugin in resolved order:
  ├── Call plugin.on_load()
  ├── Register with PluginRegistry
  └── If default-enabled: call plugin.on_enable()
  │
  ▼
PluginRegistry ready
```

### 7.3 Plugin Manifest (pyproject.toml)

A plugin is a Python package that declares, in its own `pyproject.toml`:

```toml
[project]
name = "aidev-provider-openai"
version = "1.0.0"

[project.entry-points."aidev.plugins"]
openai = "aidev_provider_openai.plugin:OpenAIPlugin"
```

The plugin class:

```
OpenAIPlugin(Plugin):
    name = "openai"
    version = "1.0.0"
    dependencies = []          # No deps on other plugins
    min_framework = "1.0.0"    # Requires core ≥ 1.0.0

    # Optionally registers an AIProvider:
    def on_load(self):
        registry.register_provider(OpenAIProvider())

    # Optionally registers checkers:
    def on_load(self):
        registry.register_checker(OpenAIChecker())
```

### 7.4 Plugin Types

| Plugin Type | Entry Point Group | Implements | Example |
|---|---|---|---|
| AI Provider | `aidev.providers` | `AIProvider` | Claude, DeepSeek, GLM |
| Platform Bridge | `aidev.platforms` | `PlatformBridge` | Watch, Xcode, HarmonyOS |
| Checker | `aidev.checkers` | `Checker` | NetworkChecker, DiskChecker |
| Hook | `aidev.hooks` | `HookScript` | Pre-commit, Post-checkout |
| MCP Template | `aidev.mcp_templates` | `MCPTemplate` | Filesystem, GitHub |

### 7.5 Plugin Isolation Rules

```
✓ A plugin MAY:
  - Import from aidev.core (interfaces, objects, events, registry)
  - Import from aidev.utils (shell, network, system)
  - Publish and subscribe to EventBus events
  - Access storage through Repository[T]

✗ A plugin MUST NOT:
  - Import from aidev.cli
  - Import from aidev.commands
  - Import from aidev.services
  - Import from another plugin directly
  - Modify the plugin registry of other plugins
  - Monkey-patch core classes
```

---

## 8. Provider Abstraction

### 8.1 Provider Interface (Full Detail)

```
Interface: AIProvider

── Identification ──
name: str                   "claude"
display_name: str           "Claude Code"
version: str                "2.1.0"
homepage: str               "https://claude.ai"
description: str            "Anthropic's CLI coding assistant"

── Capabilities ──
capabilities: set[Capability]
    CHAT          Can the tool chat?
    CODE_GEN      Can it generate code?
    CODE_REVIEW   Can it review diffs?
    AGENT         Does it support sub-agents?
    MCP_CLIENT    Can it consume MCP servers?
    MCP_SERVER    Can it act as an MCP server?
    SKILL         Does it support skills/slash commands?
    HOOK          Does it support hooks?
    WATCH         Does it have watch/notify?
    SELF_UPDATE   Can it update itself?

── Lifecycle ──
install() → Result
    Install the AI tool. Download binary, run installer, verify.
uninstall() → Result
    Remove the AI tool. Clean up config if user confirms.
update(version: str | None = None) → UpdateResult
    Update to latest (or specific version). Pre-backup, update, verify.
rollback() → Result
    Rollback to the previous version.

── Health ──
check_health() → list[CheckResult]
    Run health checks:
    - Is the binary present and executable?
    - Is auth configured (API key / OAuth token valid)?
    - Can it reach its API endpoint?
    - Are permissions correct?
    - Is the version compatible with current OS?

── Config ──
get_config_schema() → dict
    JSON Schema for this provider's config.
validate_config(config: dict) → list[ValidationError]
    Validate a config dict against the schema.

── Runtime ──
get_status() → ProviderStatus
    Current runtime status: HEALTHY, DEGRADED, DOWN, NOT_INSTALLED.
get_cli_path() → Path | None
    Path to the CLI binary, if installed.
get_version() → str | None
    Currently installed version, or None.
```

### 8.2 Result Types

```
Result:
    success: bool
    message: str
    data: Any | None

UpdateResult(Result):
    from_version: str | None
    to_version: str
    backup_id: str | None      # Auto-backup before update

ValidationError:
    field: str                  "api_key"
    message: str                "API key must be 32 hex chars"
    code: str                   "invalid_format"
```

### 8.3 How to Add a New Provider

Adding a new AI provider (e.g., "Gemini") requires zero changes to core code:

1. Create a new Python package `aidev-provider-gemini`
2. Implement `GeminiProvider(AIProvider)` with all required methods
3. Declare `[project.entry-points."aidev.providers"]` in `pyproject.toml`
4. Publish to PyPI (or install from local path)

The user runs:
```
aidev provider add gemini
aidev provider config gemini set api_key "xxx"
aidev doctor --provider gemini
```

The core never needs to know about Gemini. The plugin system discovers it automatically.

---

## 9. Future Roadmap

### v1.0 — Foundation (MVP)

**Goal**: One CLI, core lifecycle, first three providers.

| Feature | Detail |
|---|---|
| `init` | Bootstrap environment with wizard |
| `doctor` | Health check for Claude Code, DeepSeek, GLM |
| `repair` | Auto-fix common issues (missing auth, broken symlinks) |
| `backup create/list/restore` | Full config backup and restore |
| `rollback` | Automatic rollback points before mutations |
| `provider add/remove/list` | Provider lifecycle for 3 built-in providers |
| `config show/get/set` | Hierarchical config management |
| `status` | Show environment status |
| `update check` | Check for available updates |
| Plugin system | Entry-point discovery, lifecycle, basic validation |
| MCP management | MCP server add/remove/start/stop (basic) |
| Hook system | Pre/post hooks for key operations |

### v2.0 — Expansion

**Goal**: More platforms, cross-device sync, richer diagnostics.

| Feature | Detail |
|---|---|
| `watch` command group | Apple Watch bridge: pairing, companion install, logs |
| `sync push/pull` | Cross-device config sync |
| `mcp templates` | Built-in MCP server templates library |
| `mcp logs` | MCP server log tailing |
| Provider marketplace | Search, install providers from PyPI |
| `doctor --watch` | Continuous health monitoring daemon |
| `backup diff` | Diff between backups |
| Provider health grading | Score-based health (not just pass/fail) |
| OpenAI, Gemini, MiniMax providers | As installable plugins |
| `skill` command group | Skill management across providers |
| `hook templates` | Built-in hook templates |
| Rich diagnostic output | Color-coded, interactive terminal UI |

### v3.0 — Ecosystem

**Goal**: Become the universal AI dev environment layer.

| Feature | Detail |
|---|---|
| HarmonyOS bridge | DevEco Studio integration, hdc management |
| Multi-machine fleet management | Manage multiple environments from one CLI |
| Web dashboard | Optional local web UI for status overview |
| `aidev agent` | Unified agent management across providers |
| Provider performance comparison | Benchmark models, suggest optimal provider |
| Automated incident response | Trigger repair on health degradation |
| Plugin sandbox | Run plugins in isolated environments |
| Telemetry (opt-in) | Anonymous usage patterns to improve defaults |
| Community plugin registry | Central plugin index (not required, but available) |
| Configuration as Code | Git-tracked, declarative environment definition |

---

## 10. Architecture Review (Self-Critique)

### 10.1 Strengths

| Aspect | Why It Works |
|---|---|
| **Plugin-first** | Every provider, platform, checker is a plugin. Core never modified for new integrations. |
| **Layered architecture** | Clear dependency direction. CLI → Command → Service → Provider/Platform → Infrastructure. |
| **Dependency Inversion** | Core defines interfaces. Providers implement them. No circular dependencies possible by construction. |
| **Event Bus decoupling** | Cross-cutting concerns (logging, metrics, hooks) don't pollute business logic. |
| **Repository pattern** | Storage backend swappable (JSON → SQLite → remote API) without changing services. |
| **Auto-rollback** | Every mutation creates a rollback point. System is resilient by default. |
| **Hierarchical config** | Defaults → User → Project → Env. Standard precedence. |

### 10.2 Weaknesses and Risks

| Risk | Severity | Mitigation |
|---|---|---|
| **Plugin compatibility breaking** | HIGH | Core must define a strict Plugin API versioning contract. Plugins declare `min_framework`. Core increments major version when breaking the contract. Need a deprecation window (2 minor versions) before removal. |
| **Startup time** | MEDIUM | Scanning 50+ entry points on every `aidev` invocation will be slow. Solution: lazy-load providers only when needed (e.g., `doctor --provider claude` only loads Claude). Cache the plugin index. |
| **Process sprawl** | MEDIUM | MCP servers, watch daemons, doctor monitors could accumulate zombie processes. Need a process supervisor (or delegate to OS launchd/systemd). Track all child PIDs in a PID file. |
| **Cross-platform shell differences** | MEDIUM | Shell commands behave differently on macOS (zsh default) vs Linux (bash default) vs Windows (PowerShell). Abstract shell operations behind `ShellExecutor` that detects the environment and adapts. |
| **Auth token storage** | HIGH | API keys, OAuth tokens — where do they live? Plaintext in config is unacceptable. Must integrate with OS keychain (macOS Keychain, Linux secret-tool, Windows Credential Manager). |
| **Over-abstraction** | LOW | The Provider interface might be too generic. Some providers have unique capabilities (e.g., Claude MCP vs DeepSeek API-only). Solution: `capabilities` flag set + optional interface extensions (`MCPProvider`, `AgentProvider`). |
| **Testing matrix explosion** | MEDIUM | Testing every provider × platform × OS combination is infeasible. Must rely on interface contracts + mocking. Each provider ships its own test suite. Core tests only test the framework. |
| **Single point of failure** | LOW | The EventBus is synchronous by default. If a hook handler crashes, does it take down the whole operation? Solution: EventBus must support fire-and-forget (async) and isolated execution per handler. |

### 10.3 Recommended Improvements

1. **Add a `Capability` negotiation layer.** Before calling a provider, the service should check `supports(CAPABILITY)` rather than assuming. This makes graceful degradation possible (e.g., "Claude doesn't support this, falling back to DeepSeek").

2. **Introduce `HealthPolicy`.** Not all health checks are equally important. Let users define policies: "API key missing = FATAL, version behind = WARNING, network timeout = WARNING after 3 retries." The current `Severity` enum is too simple.

3. **Add `EnvironmentProfile`.** A user might have "work" and "personal" AI environments with different providers and configs. Allow `aidev --profile work doctor` to switch contexts. Profiles share the core but isolate provider configs.

4. **Consider a dry-run mode for ALL commands.** `--dry-run` should exist on `update`, `repair`, `rollback`, `backup restore`, `provider add` — any command that mutates state. This is a universal safety net.

5. **MCP server sandboxing.** MCP servers run arbitrary commands. v1 can trust the user, but v2 should support running them in containers or with resource limits (memory, CPU, network).

6. **Audit log.** Every mutation (provider added, config changed, repair applied) should be written to an append-only audit log. This enables debugging ("why is my config broken?") and rollback.

7. **Schema evolution for config.** Config format will change across versions. Need a config migration system (similar to Alembic for databases) so upgrading `aidev` doesn't break existing configs.

8. **Plugin signing (v3+).** If there's a community plugin registry, plugins should be signed. `aidev plugin install` should verify signatures before execution. This is a security baseline for untrusted code.

---

## Summary

This architecture defines:

- **7 layers**: CLI → Command → Service → Provider/Platform → Infrastructure, with EventBus as the nervous system
- **16 command groups**: Comprehensive CLI for environment, provider, MCP, hook, plugin, watch, and sync management
- **11+ core objects**: Environment, Provider, HealthReport, Backup, RollbackPoint, ConfigNode, MCPServer, Hook, Event, Plugin, Checker
- **Plugin system**: Zero-core-change extensibility via Python entry points
- **Provider abstraction**: Clean interface that any AI service can implement
- **3-phase roadmap**: v1 Foundation → v2 Expansion → v3 Ecosystem

The architecture prioritizes extensibility and safety. Every design decision — from the event bus to the rollback system to the plugin isolation rules — serves the goal of building a tool that can grow for years without architectural debt forcing a rewrite.
