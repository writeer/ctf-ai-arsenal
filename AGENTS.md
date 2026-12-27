# AGENTS.md — ctf-ai-arsenal 统合入口

本仓库是 59 个 CTF / 安全 AI / AI 漏洞发现项目的**索引 + 部署 + 冒烟测试**统合层，面向在 Windows 上工作的 AI Agent（Claude Code / Codex / 其他支持 MCP 与 Agent Skills 的客户端）。
第三方项目代码不入库，统一由 `scripts/deploy.py` 拉到 `vendor/`（已 `.gitignore`）；npm/PyPI/Release 工件型项目在 `vendor/<owner>__<name>/` 内安装依赖或二进制。当前机器的部署与测试结果见 [reports/status.json](reports/status.json)。

## 1. 目录结构

```
.
├── AGENTS.md            # 本文件：Agent 调用总入口
├── README.md            # 项目说明 / 部署与测试结果 / 复现方式
├── manifest.json        # 59 个仓库清单：分类、star 快照、部署策略与 deployment_class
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
| AI Agent/MCP/Skill 上线前安全扫描 | `highflame-ai__ramparts`、`sinewaveai__agent-security-scanner-mcp`、`Tencent__AI-Infra-Guard` | 先用 Ramparts/`agent-security-scanner-mcp` 做本地静态扫描；AIG 的 `aig-mcp-scan`/`aig-skill-scan` 可做 LLM 深度审计（需 Key） |
| LLM/Prompt/Agent/RAG 红队与漏洞扫描 | `NVIDIA__garak`、`promptfoo__promptfoo`、`Tencent__AI-Infra-Guard` | `python -m garak --help`；`node node_modules/promptfoo/dist/src/entrypoint.js redteam --help`；真实扫描必须配置授权目标/模型 |
| Agentic 白盒 SAST / 代码审计 | `google__mantis`、`agentgg-dev__agentgg`、`nealbridges__VulnHunter`、`GitHubSecurityLab__seclab-taskflow-agent` | 先读对应 `SKILL.md`/CLI help；审计本地仓库或自有代码，PoC/补丁必须隔离执行并人工复核 |
| LLM API 越狱/Fuzzing | `cyberark__FuzzyAI` | `.venv\Scripts\fuzzyai.exe --help`；仅对自有/授权模型端点使用，Ollama 未安装 |
| Windows 原生核心的 AI 渗透 Agent | `GH05TCREW__pentestagent` | `.venv\Scripts\pentestagent.exe --help`；Docker/Kali 后端未配置，禁止直接对外部目标运行 |

## 3. MCP 接入

### 3.1 Des-CTF-Knowledge 原理检索（已实测通过）

```json
{
  "mcpServers": {
    "des-ctf-principles": {
      "command": "E:/1AA/VerCoding/CTF/vendor/Dest1ny-Sec__Des-CTF-Knowledge/.venv/Scripts/python.exe",
      "args": ["E:/1AA/VerCoding/CTF/vendor/Dest1ny-Sec__Des-CTF-Knowledge/mcp/server.py"]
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
{"mcpServers": {"jshook": {"command": "node", "args": ["E:/1AA/VerCoding/CTF/vendor/vmoranv__jshookmcp/node_modules/@jshookmcp/jshook/dist/index.mjs"]}}}
```

环境变量：`MCP_TRANSPORT=stdio|http`，`MCP_TOOL_PROFILE=search|workflow|full`。

### 3.3 communitytools MCP

`vendor/transilienceai__communitytools/mcp/transilience-vuln/server.py`，依赖 `mcp` + `httpx`，调用 Transilience 外部 API（需要其 API Key）。

### 3.4 Cheat Engine MCP

`vendor/miscusi-peek__cheatengine-mcp-bridge/MCP_Server/mcp_cheatengine.py`，依赖 `mcp>=1.28,<2` + `pywin32`；需本机启动 Cheat Engine 并加载 `ce_mcp_bridge.lua`。

### 3.5 Ramparts MCP/Skill 安全扫描（Windows 二进制）

```json
{
  "mcpServers": {
    "ramparts": {
      "command": "E:/1AA/VerCoding/CTF/vendor/highflame-ai__ramparts/ramparts.exe",
      "args": ["mcp-stdio"]
    }
  }
}
```

常用 CLI（不启动 MCP 也可直接用）：

```powershell
cd E:\1AA\VerCoding\CTF\vendor\highflame-ai__ramparts
.\ramparts.exe skills scan ..\ljagiello__ctf-skills\ctf-web\SKILL.md --json --timeout 30
.\ramparts.exe scan-config
```

### 3.6 agent-security-scanner-mcp（代码 / MCP / 依赖幻觉审计）

```json
{
  "mcpServers": {
    "agent-security-scanner": {
      "command": "node",
      "args": ["E:/1AA/VerCoding/CTF/vendor/sinewaveai__agent-security-scanner-mcp/node_modules/agent-security-scanner-mcp/index.js"]
    }
  }
}
```

CLI 优先用于一次性扫描：

```powershell
cd E:\1AA\VerCoding\CTF\vendor\sinewaveai__agent-security-scanner-mcp
node node_modules\agent-security-scanner-mcp\index.js scan-project . --verbosity compact
node node_modules\agent-security-scanner-mcp\index.js scan-project ..\..\Dest1ny-Sec__Des-CTF-Knowledge\mcp --verbosity compact
# scan-mcp 的位置参数是本地 MCP server 入口/路径（不支持 --help 占位），使用前先确认目标入口文件
```

### 3.7 promptfoo MCP（可选）

promptfoo 0.128.0 的入口为 `node_modules/promptfoo/dist/src/entrypoint.js`；`mcp` 子命令默认 HTTP，接入 stdio 客户端时必须显式传 `--transport stdio`：

```json
{
  "mcpServers": {
    "promptfoo": {
      "command": "node",
      "args": ["E:/1AA/VerCoding/CTF/vendor/promptfoo__promptfoo/node_modules/promptfoo/dist/src/entrypoint.js", "mcp", "--transport", "stdio"]
    }
  }
}
```

真实红队/评测仍需模型 Provider、目标或 `promptfooconfig.yaml`，且只能用于授权目标。

## 4. 技能包（Agent Skills 格式，直接挂给 Claude Code / Codex）

- `vendor/ljagiello__ctf-skills/`：`ctf-web`、`ctf-pwn`、`ctf-crypto`、`ctf-reverse`、`ctf-forensics`、`ctf-misc`、`ctf-osint`、`ctf-ai-ml`、`ctf-malware`、`ctf-similar-search`、`ctf-writeup`，每个目录有 `SKILL.md`
- `vendor/wgpsec__AboutSecurity/skills/`：16 大类 249 个 `SKILL.md`（exploit 76 / tool 44 / cloud 27 / lateral 18 / code-audit 16 …）
- `vendor/transilienceai__communitytools/skills/`：49 个 `SKILL.md`
- `vendor/index-login__MobileRE-Skill/`：`AGENTS.md` + `references/` + `tools/`
- `vendor/google__mantis/skills/`：Mantis 漏洞发现、复现、补丁与报告 Skills；先跑 `python test_skills_integrity.py`
- `vendor/nealbridges__VulnHunter/` 与仓库内隔离副本 `.installed-skills/`：`vulnhunt`、`vulnhunter-run`、`vulnhunter-fix` 等 Skills；不要未经确认运行官方 `install.cmd` 写入全局 Agent 目录，本仓库步骤已把目标重定向到 vendor 内
- `vendor/GitHubSecurityLab__seclab-taskflows/`（reference）：YAML 任务流示例，配合 `GitHubSecurityLab/seclab-taskflow-agent` CLI 使用

## 5. 已实测的调用命令（Windows，2026-12-27 更新）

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

# AI 漏洞发现扩展（2026-12-27）
cd vendor/Tencent__AI-Infra-Guard && .venv/Scripts/aig-skill-scan.exe --help
cd vendor/highflame-ai__ramparts && .\ramparts.exe --version
cd vendor/NVIDIA__garak && .venv/Scripts/python.exe -m garak --version
cd vendor/promptfoo__promptfoo && node node_modules/promptfoo/dist/src/entrypoint.js --version
cd vendor/sinewaveai__agent-security-scanner-mcp && node node_modules/agent-security-scanner-mcp/index.js --help
cd vendor/google__mantis && python test_skills_integrity.py
cd vendor/agentgg-dev__agentgg && node node_modules/agentgg/dist/cli.js --help
cd vendor/nealbridges__VulnHunter && dir .installed-skills
cd vendor/GH05TCREW__pentestagent && .venv/Scripts/pentestagent.exe --help
cd vendor/cyberark__FuzzyAI && .venv/Scripts/fuzzyai.exe --help
cd vendor/GitHubSecurityLab__seclab-taskflow-agent && .venv/Scripts/seclab-taskflow-agent.exe --help
```

## 6. AI 漏洞自动发现扩展的使用边界与重型隔离区

### 6.1 已纳入 Windows 统一部署的能力

- **静态优先、无需模型 Key 的冒烟**：Ramparts 可扫描本地 MCP 配置/Skill Markdown；`agent-security-scanner-mcp` 可扫描本地项目、MCP 目录、提示词和依赖幻觉；Mantis/VulnHunter 提供 Agent Skills 与检查流程。
- **需要模型才能完成深度分析的工具**：AIG Skill/MCP/Agent Scan、Garak、Promptfoo、AgentGG、FuzzyAI、SecLab Taskflow、PentestAgent。本次只验证安装、版本、help、本地静态扫描或 MCP 握手；没有配置任何外部模型 Key，也没有对外部目标发起渗透。
- **调用顺序建议**：先用 Ramparts / `agent-security-scanner-mcp` 做低成本本地静态检查 → 再用 AIG/AgentGG/Mantis/VulnHunter 做 Agentic 审计 → 只有在授权靶场和隔离环境中才考虑 PentestAgent/Strix 等主动攻击能力。

### 6.2 重型能力：已登记但**未配置**，需单独许可

以下项目在 `manifest.json` 中为 `mode=reference`、`deployment_class=heavy-isolated` 或 `toolchain-pending`；本轮没有启动 Docker/WSL/Kali，没有安装 Ollama/ffuf/Go 工具链，也没有运行其攻击流程：

| 项目 | 隔离原因 | 启用前需要确认 |
|---|---|---|
| `usestrix/strix` | 自主渗透 Agent，强依赖 Docker 沙箱、Caido、LLM Key | 启动并确认 Docker Linux daemon；隔离靶场、授权范围、Key 与资源限制 |
| `vxcontrol/pentagi` | Docker Compose 多 Agent 平台，含数据库/向量库/模型网关 | 许可启动容器与端口规划；选择 Ollama/vLLM/OpenAI 兼容网关 |
| `0x4m4/hexstrike-ai` | 150+ 工具主要面向 Kali/Linux | Kali/WSL/容器与工具安装方案；MCP 客户端和 Key |
| `samugit83/redamon` | Kali 沙箱、攻击面图、人工批准和修复 PR | Docker/Kali、图存储、批准闸门、靶场与仓库写权限边界 |
| `pikpikcu/airecon` | Ollama + Kali Docker + TUI | 安装/启动 Ollama 与模型、Kali 容器、内存资源 |
| `OWASP/Xpsd` | 官方推荐 Docker；原生需 Go 1.25+、ast-grep、Copilot CLI/Key | 选择 Docker 路线或许可安装 Go/ast-grep/Copilot 授权 |
| `Invicti-Security/brainstorm` | 需 ffuf + Ollama；无 LICENSE、上游停更 | 是否允许安装 ffuf/Ollama；仅作本地研究，不用于未授权 Web 目标 |
| `BaaRai/ARTEX` | 新建仓库 star/fork 异常、AGPL-3.0、自主攻击能力 | 先做供应链、发布包、网络回连和依赖审计，再在隔离靶场评估 |
| `BitterSecurity/Decepticon` | 自主攻击 Agent | 隔离网络/靶场、模型 Key、操作审计、人工批准和授权范围 |

如需配置上述任一项，先由用户明确选择项目、目标范围（本机/靶场/自有资产）、是否允许启动 Docker Desktop/WSL/Kali 或安装 Ollama/ffuf/Go，再单独部署；不要把重型容器、主动扫描或外部模型调用混入默认 `deploy.py all`。

## 7. 本机限制（不要在 Windows 上对这些命令抱预期）

| 仓库 | 状态 | 原因 |
|---|---|---|
| `RocketMaDev__pwndbg-mcp` | Windows 依赖安装/import 通过 | 真实调试仍需要 Linux + gdb + pwndbg；Windows 不提供完整 pwndbg 运行时 |
| `0ca__BoxPwnr` | 安装成功、启动失败 | `ModuleNotFoundError: termios`，pty 为 Unix-only；需 WSL/Linux |
| `LING71671__open-reverselab` | 783 passed / 18 skipped / 1 failed | ① `kb/` 是未拉取的 submodule；② 唯一失败为 Node v26 的 `node --test` 输出格式与旧断言不兼容 |
| `ze-mu-zhou__IDACLI` | 233 passed / 3 failed / 2 skipped | 3 条 Windows 平台差异（保留文件名、stdout/stderr 捕获） |
| `transilienceai__communitytools` | linter 有违规 | 部分 LINK 指向未拉取的 `projects/`；另有上游自身 SINGLE_OWNER 违规 |
| Docker/WSL/Kali/Ollama/ffuf/Go 相关重型项目 | 只登记隔离，未配置 | 本机有 Docker CLI 29.1.3 与 WSL2（Ubuntu/docker-desktop/kali-linux 均为 Stopped），但 Docker Linux daemon 未确认可用；`ollama`、`ffuf`、`go`、`cargo` 不在当前 PATH |
| 所有需 LLM API Key / 真机（Android、Cheat Engine、IDA、Ghidra）的仓库 | 只做到安装、import、help 或离线静态扫描 | 未配置模型密钥和对应商业/桌面软件；真实运行需用户提供配置 |

## 8. 维护约定

1. `vendor/` 不入库；需要重建时运行 `python scripts/deploy.py all`（或 `clone|install|test` + 仓库名过滤）。
2. 所有 Python `.venv` 都经 `uv` 创建；需要 3.12/3.11/3.14 的仓库已在 `steps.json` 中显式指定，不要依赖系统默认 Python。
3. `clone` 支持 `full`、`sparse:<paths>`、`npm`（生成最小 `package.json`）和 `none`（PyPI/Release/纯工件项目）；`artifacts` 可声明 Windows 二进制下载（可选 `sha256` 校验），`env` 可声明每个项目独立的镜像/缓存/运行变量。
4. 改依赖版本时同步更新 `manifest.json`、`steps.json` 的 `install`/`result` 与 `reports/status.json`。
5. 本机访问 `github.com:443` 偶发超时，克隆失败可重试；若持续失败，用 GitHub API/Release/codeload 下载到 `vendor/<owner>__<name>/`，或改用官方 npm/PyPI 包并把 `clone` 标为 `npm`/`none`。
6. 新增仓库：先在 `manifest.json` 登记（`mode: deploy|reference` 与 `deployment_class`），再在 `steps.json` 写步骤，最后跑 `deploy.py` 并更新 `reports/status.json`。
7. 重型 WSL/Kali/Docker/Ollama/ffuf/Go 能力不得加入默认安装；必须先说明配置变更、目标范围和授权边界，得到用户许可后再单独部署。
8. 只使用这些工具做**已授权**的 CTF / 靶场 / 自有系统 / 本地仓库测试；扫描第三方目标前必须确认授权。
