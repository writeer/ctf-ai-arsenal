# AGENTS.md — ctf-ai-arsenal 统合入口

本仓库是 38 个 CTF / 安全 AI 项目的**索引 + 部署 + 冒烟测试**统合层，面向在 Windows 上工作的 AI Agent（Claude Code / Codex / 其他支持 MCP 与 Agent Skills 的客户端）。
第三方项目代码不入库，统一由 `scripts/deploy.py` 拉到 `vendor/`（已 `.gitignore`）。当前机器的部署与测试结果见 [reports/status.json](reports/status.json)。

## 1. 目录结构

```
.
├── AGENTS.md            # 本文件：Agent 调用总入口
├── README.md            # 项目说明 / 部署与测试结果 / 复现方式
├── manifest.json        # 38 个仓库清单：分类、star 快照、部署策略（deploy|reference）
├── scripts/
│   ├── deploy.py        # 统一部署脚本（clone / install / test / all / list / status）
│   ├── steps.json       # 每个可部署仓库的安装与冒烟命令
│   └── mcp_smoke.py     # 通用 MCP stdio 冒烟测试（initialize → tools/list → tools/call）
├── reports/status.json  # 本次部署的钉定 commit 与测试结论
└── vendor/              # 第三方仓库（不入库，运行 deploy.py 生成）
    └── <owner>__<name>/
```

## 2. 任务路由：先看这里再动手

| 任务 | 首选工具（vendor 路径） | 怎么用 |
|---|---|---|
| 查 CTF 原理/机制/知识 | `Dest1ny-Sec__Des-CTF-Knowledge` | 启动 MCP（见 §3.1），先 `search` → `read_principle` → `related_principles` |
| CTF 分方向解法手册（web/pwn/crypto/rev/forensics） | `ljagiello__ctf-skills` | 读 `ctf-*/SKILL.md`；12 个技能目录各自独立 |
| 中文渗透/CTF 技能库（249 个 SKILL） | `wgpsec__AboutSecurity/skills/` | 先跑 `python scripts/generate-index.py --stats` 查目录 |
| 渗透/CTF skills + MCP | `transilienceai__communitytools` | `skills/`、`mcp/transilience-vuln/server.py` |
| 移动端逆向（Frida/脱壳/dex） | `index-login__MobileRE-Skill` | `tools/*.py` + `references/` |
| Ghidra/Frida/x64dbg/Rizin 自动化 | `LING71671__open-reverselab` | `scripts/`、`tools/`（Tauri 桌面端 `desktop/` 未构建） |
| JS 逆向 MCP（Frida/CDP/反混淆） | `vmoranv__jshookmcp/node_modules/@jshookmcp/jshook` | `node dist/index.mjs`，默认 stdio MCP |
| Cheat Engine 内存 | `miscusi-peek__cheatengine-mcp-bridge/MCP_Server` | 需本机启动 Cheat Engine |
| IDA Pro 驱动 | `ze-mu-zhou__IDACLI` | `uv run --no-sync ida-ai <target>`，需 IDA |
| 多模型并行解 CTFd 题 | `verialabs__ctf-agent` | `uv run --no-sync ctf-solve --help`（已钉 pydantic-ai<2） |
| LLM 安全基准评测 | `KryptSec__oasis`、`dreadnode__AIRTBench-Code`、`0ca__BoxPwnr` | `node bin/oasis --help`；其余见 §5 |
| 学术基线 Agent | `NYU-LLM-CTF__nyuctf_agents` | `run_dcipher.py` / `run_baseline.py`，需 LLM API + Docker |
| 竞赛 Agent 方案参考 | `erfnzdeh__Divar-AI-Contest` | 各子目录 `python_requirements.txt` |
| 论文代码（LLM 解 CTF） | `tszdanger__CTFKnow` | `prompts.py`、`run.py` |

## 3. MCP 接入

### 3.1 Des-CTF-Knowledge 原理检索（已实测通过）

```json
{
  "mcpServers": {
    "des-ctf-principles": {
      "command": "E:/VibeCoding/ctf/vendor/Dest1ny-Sec__Des-CTF-Knowledge/.venv/Scripts/python.exe",
      "args": ["E:/VibeCoding/ctf/vendor/Dest1ny-Sec__Des-CTF-Knowledge/mcp/server.py"]
    }
  }
}
```

- 5 个工具：`search`、`read_principle`、`related_principles`、`list_families`、`health`
- 契约：`mcp>=1.0,<2`（v2 移除了 `mcp.server.fastmcp`，装 v2 会静默不响应）
- 自检：`python scripts/mcp_smoke.py --cwd vendor/Dest1ny-Sec__Des-CTF-Knowledge --call health --call 'search {"query":"反序列化"}' -- <venv python> mcp/server.py`
- 数据文件 `principles/` 共 53MB：`CORE-NODES.jsonl` + `PRINCIPLE-GRAPH.json` 来自上游；`CORE-NODES.json` 由 jsonl 重建；`RETRIEVAL-INDEX.json` 由 `tools/build_core_index.py` 本地生成（2511 节点 / 76 族 / 13165 边，与上游 README 一致）

### 3.2 jshookmcp（JS 逆向）

```json
{"mcpServers": {"jshook": {"command": "node", "args": ["E:/VibeCoding/ctf/vendor/vmoranv__jshookmcp/node_modules/@jshookmcp/jshook/dist/index.mjs"]}}}
```

环境变量：`MCP_TRANSPORT=stdio|http`，`MCP_TOOL_PROFILE=search|workflow|full`。

### 3.3 communitytools MCP

`vendor/transilienceai__communitytools/mcp/transilience-vuln/server.py`，依赖 `mcp` + `httpx`，调用 Transilience 外部 API（需要其 API Key）。

### 3.4 Cheat Engine MCP

`vendor/miscusi-peek__cheatengine-mcp-bridge/MCP_Server/mcp_cheatengine.py`，依赖 `mcp>=1.28,<2` + `pywin32`；需本机启动 Cheat Engine 并加载 `ce_mcp_bridge.lua`。

## 4. 技能包（Agent Skills 格式，直接挂给 Claude Code / Codex）

- `vendor/ljagiello__ctf-skills/`：`ctf-web`、`ctf-pwn`、`ctf-crypto`、`ctf-reverse`、`ctf-forensics`、`ctf-misc`、`ctf-osint`、`ctf-ai-ml`、`ctf-malware`、`ctf-similar-search`、`ctf-writeup`，每个目录有 `SKILL.md`
- `vendor/wgpsec__AboutSecurity/skills/`：16 大类 249 个 `SKILL.md`（exploit 76 / tool 44 / cloud 27 / lateral 18 / code-audit 16 …）
- `vendor/transilienceai__communitytools/skills/`：49 个 `SKILL.md`
- `vendor/index-login__MobileRE-Skill/`：`AGENTS.md` + `references/` + `tools/`

## 5. 已实测的调用命令（Windows，2026-12-26）

```bash
# CTF 技能包自检
cd vendor/ljagiello__ctf-skills && .venv/Scripts/python.exe -m pytest tests -q

# OASIS 基准 CLI
cd vendor/KryptSec__oasis && node bin/oasis --help

# IDACLI（需 IDA）
cd vendor/ze-mu-zhou__IDACLI && uv run --no-sync ida-ai --help

# verialabs ctf-agent（已钉 pydantic-ai<2）
cd vendor/verialabs__ctf-agent && uv run --no-sync ctf-solve --help

# AIRTBench 导入检查
cd vendor/dreadnode__AIRTBench-Code && uv run --no-sync python -c "import airtbench"

# jshookmcp
cd vendor/vmoranv__jshookmcp && node node_modules/@jshookmcp/jshook/dist/index.mjs --version

# open-reverselab 测试
cd vendor/LING71671__open-reverselab && .venv/Scripts/python.exe -m pytest --tb=no -q

# AboutSecurity 技能索引
cd vendor/wgpsec__AboutSecurity && python scripts/generate-index.py --stats
```

## 6. 本机限制（不要在 Windows 上对这些命令抱预期）

| 仓库 | 状态 | 原因 |
|---|---|---|
| `RocketMaDev__pwndbg-mcp` | 安装失败 | `pwntools → unicorn` 在 Windows 无轮子，构建报 WinError 2；本身也需要 Linux + pwndbg |
| `0ca__BoxPwnr` | 安装成功、启动失败 | `ModuleNotFoundError: termios`，pty 为 Unix-only |
| `LING71671__open-reverselab` | 782/802 通过 | ① `kb/` 是未拉取的 submodule；② 1 条用例断言 Node 旧版 `node --test` 输出格式，Node 24 已改 |
| `ze-mu-zhou__IDACLI` | 233/236 通过 | 3 条 Windows 平台差异（保留文件名、stdout 捕获） |
| `transilienceai__communitytools` | linter 有违规 | 部分 LINK 指向未拉取的 `projects/`；另有上游自身 SINGLE_OWNER 违规 |
| 所有需 Docker / LLM API Key / 真机（Android、Cheat Engine、IDA、Ghidra）的仓库 | 只做到安装与 import/编译 | 本机没有 Docker、WSL 与对应商业/桌面软件 |

## 7. 维护约定

1. `vendor/` 不入库；需要重建时运行 `python scripts/deploy.py all`（或 `clone|install|test` + 仓库名过滤）。
2. 所有 `.venv` 都经 `uv` 创建；`uv` 默认系统 Python 为 3.9，需要 3.12 的仓库已在 `steps.json` 中显式指定。
3. 改依赖版本时同步更新 `steps.json` 的 `install`/`result` 与 `reports/status.json`。
4. 本机访问 `github.com:443` 偶发超时，克隆失败可重试；若持续失败，用 GitHub API 逐文件下载（`gh api repos/<r>/contents/<path> -H "Accept: application/vnd.github.raw"`）到 `vendor/<owner>__<name>/`。
5. 新增仓库：先在 `manifest.json` 登记（`mode: deploy|reference`），再在 `steps.json` 写步骤，最后跑 `deploy.py` 并更新 `reports/status.json`。
6. 只使用这些工具做**已授权**的 CTF / 靶场 / 自有目标测试。
