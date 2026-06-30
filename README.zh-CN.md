# AI Dev Environment Manager

**aidev** — 统一管理所有 AI 编码助手和开发工具链的命令行平台。

[English](README.md) | [中文](README.zh-CN.md)

```bash
aidev doctor          # 一键检查所有 AI 工具的健康状态
aidev repair --all    # 自动修复配置问题（修前自动备份）
aidev backup create   # 快照整个环境状态
aidev provider list   # 查看已安装的 AI 供应商
```

## 为什么需要它？

你同时使用 Claude Code、DeepSeek、GLM、MCP Server、Hooks、Apple Watch Bridge、Xcode、HarmonyOS……每个工具都有自己的配置格式、认证方式、更新节奏。你成了人肉集成层——靠 shell 脚本、dotfiles 和祈祷维持一切运转。

**aidev** 就是所有这些工具的统一控制面板。

## 快速开始

```bash
pip install aidev
aidev init
aidev doctor
```

## 架构

7 层架构：CLI → Command → Service → Provider → Platform → Infrastructure，以 EventBus 为神经系统。

- **插件优先**：每个 AI 供应商、平台桥接、检查器都是插件，通过 Python 入口点发现
- **安全第一**：所有变更操作前自动创建回滚点，所有破坏性命令支持 `--dry-run`
- **零改动扩展**：添加 OpenAI、Gemini 等供应商不需要修改核心代码

详见 [docs/architecture.md](docs/architecture.md)。

## 命令列表

| 命令 | 说明 |
|---|---|
| `init` | 初始化 AI 开发环境 |
| `doctor` | 检查所有组件的健康状态 |
| `repair` | 自动修复损坏的配置 |
| `status` | 显示当前环境状态 |
| `backup` | 备份和恢复环境状态 |
| `rollback` | 回滚到之前的状态 |
| `update` | 更新组件（自身、供应商、插件） |
| `provider` | 管理 AI 供应商 |
| `mcp` | 管理 MCP 服务器 |
| `plugin` | 管理插件 |
| `hook` | 管理钩子 |
| `config` | 管理 aidev 配置 |
| `watch` | 管理手表桥接 |
| `agent` | 管理代理 |
| `skill` | 管理技能 |
| `sync` | 跨设备同步 |

## 环境要求

- Python 3.11+
- macOS 或 Linux

## 开发

```bash
git clone git@github.com:rcyn111/ai-dev-manager.git
cd ai-dev-manager
pip install -e ".[dev]"
pytest
```

## 许可证

MIT
