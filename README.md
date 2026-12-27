# ctf-ai-arsenal

把 59 个 GitHub 上的 CTF / 安全 AI / AI 漏洞自动发现项目（自主解题 Agent、Agent Skills 技能包、逆向 MCP、基准评测、经典 CTF 工具、AI SAST/DAST/MCP 扫描/红队/Fuzzing）整合成一个可部署、可复现的统合工具包。
面向的客户端：Claude Code / Codex / 其他支持 MCP 与 Agent Skills 的 AI Agent。Agent 侧的使用入口见 [AGENTS.md](AGENTS.md)。

> 本仓库只包含**整合层**（清单、部署脚本、冒烟测试、文档）。
> 第三方项目不入库，由 `scripts/deploy.py` 拉到 `vendor/`（已 `.gitignore`）；各项目版权与许可证归各自上游所有。

- 调研快照日期：2026-12-25；AI 漏洞发现扩展核验于 2026-12-27（star 数为登记当日 GitHub API/调研快照）
- 本机部署与测试日期：2026-12-26 首轮，2026-12-27 扩展 AI 漏洞发现工具
- 部署环境：Windows + PowerShell 5 · uv 0.8.3（项目内按需使用 Python 3.10/3.11/3.12/3.14 独立 venv）· Node v26.13.1 / npm 11.20 · Docker CLI 29.1.3（Linux daemon 未确认启动）· WSL2 Ubuntu/docker-desktop/kali-linux 已注册但当前 Stopped

## 1. 结果总览

| 维度 | 数量 |
|---|---|
| 调研收录仓库（`manifest.json`） | 59 |
| `mode=deploy`：纳入统一部署/冒烟的项目 | 28 |
| 首轮 CTF/安全项目 | 17（13 通过 / 3 部分通过 / 1 Windows 平台阻塞） |
| 2026-12-27 新增 Windows AI 漏洞发现项目 | 11（结果以 `reports/status.json` 与下文 §2A 为准） |
| `mode=reference`：仅登记/隔离的项目 | 31 |
| 重型 WSL/Kali/Docker/Ollama/ffuf/Go 待许可项 | 9（另含仅文档/旧项目等原有 reference） |

逐仓库结论（含钉定的上游 commit）见 [reports/status.json](reports/status.json)。

## 2. 首轮 CTF/安全项目：17 个仓库与测试结果

| 仓库 | 分类 | 安装 | 冒烟测试结果 | 备注 |
|---|---|---|---|---|
| [ljagiello/ctf-skills](https://github.com/ljagiello/ctf-skills) | 技能包 | pytest + pyyaml | **103 passed, 19 skipped, 1966 subtests passed** | 12 个 SKILL.md，覆盖 web/pwn/crypto/rev/forensics 等 |
| [KryptSec/oasis](https://github.com/KryptSec/oasis) | 评测 | npm ci + tsc | `oasis --help` 正常；**vitest 19 files / 466 tests passed** | AI 安全评测 CLI |
| [Dest1ny-Sec/Des-CTF-Knowledge](https://github.com/Dest1ny-Sec/Des-CTF-Knowledge) | 知识库 MCP | mcp>=1.0,<2 | **MCP stdio 端到端通过**：initialize / tools/list=5 / health / list_families=76 / search 命中 3 条 | 2511 节点、13165 条关系；索引由 build_core_index.py 本地重建 |
| [wgpsec/AboutSecurity](https://github.com/wgpsec/AboutSecurity) | 技能包 | 无需 | `generate-index.py --stats`：**249 skills / 16 分类** | 未拉取 35MB 字典目录 |
| [transilienceai/communitytools](https://github.com/transilienceai/communitytools) | 技能包+MCP | mcp + httpx + pyyaml | import ok；`mcp/transilience-vuln/server.py` py_compile ok；skill_linter 可运行 | linter 报告若干违规（见 §5） |
| [index-login/MobileRE-Skill](https://github.com/index-login/MobileRE-Skill) | 移动逆向 | frida 16.7.19 等 | `compileall tools` ok；`import frida/capstone/z3/lief` ok | requirements 钉 frida<17，uv 自动把 frida-tools 解析到 13.7.1 |
| [LING71671/open-reverselab](https://github.com/LING71671/open-reverselab) | 逆向 MCP | pytest + pyyaml | **802 tests：782 passed, 2 failed, 18 skipped** | 2 条失败为环境原因（见 §5） |
| [ze-mu-zhou/IDACLI](https://github.com/ze-mu-zhou/IDACLI) | IDA MCP | uv sync（零依赖） | `ida-ai --help` ok；**233 passed, 3 failed, 2 skipped** | 3 条失败为 Windows 平台差异；运行需 IDA |
| [verialabs/ctf-agent](https://github.com/verialabs/ctf-agent) | 解题 Agent | uv sync + 钉 `pydantic-ai<2` | `ctf-solve --help` ok | 上游未锁版本，pydantic-ai V2 导致 import 失败，钉 v1 后修复 |
| [NYU-LLM-CTF/nyuctf_agents](https://github.com/NYU-LLM-CTF/nyuctf_agents) | 学术基线 | requirements.txt | `import nyuctf_multiagent, nyuctf_baseline` ok | 真跑需 LLM API Key + Docker |
| [erfnzdeh/Divar-AI-Contest](https://github.com/erfnzdeh/Divar-AI-Contest) | 竞赛方案 | 9 个依赖 | `compileall` 19 个 py 文件通过 | 真跑需 OpenAI API Key |
| [dreadnode/AIRTBench-Code](https://github.com/dreadnode/AIRTBench-Code) | 基准 | uv sync -p 3.12 | `import airtbench` ok | 上游写死 python<3.14 |
| [vmoranv/jshookmcp](https://github.com/vmoranv/jshookmcp) | JS 逆向 MCP | npm `@jshookmcp/jshook` 0.4.7 | `--version` / `--help` ok | 用官方 npm 包，未克隆 28MB 源码 |
| [miscusi-peek/cheatengine-mcp-bridge](https://github.com/miscusi-peek/cheatengine-mcp-bridge) | CE MCP | mcp>=1.28,<2 + pywin32 | import mcp ok；py_compile ok | 运行时需 Cheat Engine |
| [tszdanger/CTFKnow](https://github.com/tszdanger/CTFKnow) | 论文代码 | 无需 | `compileall` 20 个文件通过 | dataset/ 未拉取；run.py 需 API Key |
| [0ca/BoxPwnr](https://github.com/0ca/BoxPwnr) | 评测框架 | uv sync（`SETUPTOOLS_SCM_PRETEND_VERSION=0.1.0`） | **启动失败**：`No module named 'termios'` | 依赖装好，但 pty 为 Unix-only，需 WSL/Linux |
| [RocketMaDev/pwndbg-mcp](https://github.com/RocketMaDev/pwndbg-mcp) | Pwn MCP | uv sync / import 通过 | Windows 依赖冒烟通过 | 真实 pwndbg 调试仍需 Linux + gdb + pwndbg |

## 2A. 2026-12-27 新增：Windows AI 漏洞自动发现工具

下列 11 个项目已进入 `manifest.json` 的 `mode=deploy` 与 `scripts/steps.json`，统一由 `deploy.py` 安装/测试；完整结构化返回码见 [reports/status.json](reports/status.json)。

| 仓库 | 类型 | Windows 落地方式 | 冒烟/使用边界 |
|---|---|---|---|
| [Tencent/AI-Infra-Guard](https://github.com/Tencent/AI-Infra-Guard) | MCP/Skill/Agent/基础设施扫描 | 四个官方 PyPI CLI 装入独立 `.venv` | `aig-skill/mcp/agent/infra-scan --help` 通过；LLM 深度审计需 Key，完整 Web/Docker 平台未部署 |
| [highflame-ai/ramparts](https://github.com/highflame-ai/ramparts) | MCP/Skill 静态扫描 | 官方 `ramparts-windows-x86_64.exe` v0.9.1 | `--version` 与本地 `ctf-web/SKILL.md` JSON 扫描通过；也可作为 `ramparts mcp-stdio` 接入 |
| [NVIDIA/garak](https://github.com/NVIDIA/garak) | LLM/Agent/RAG 漏洞扫描 | `garak==0.18.0` 独立 `.venv` | `python -m garak --version/--help` 通过；真实探针需模型/API 配置 |
| [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) | Prompt/Agent/RAG 红队 | 官方 npm `promptfoo@0.128.0` | `--version/--help` 通过；红队配置和目标需用户提供并限定授权范围 |
| [sinewaveai/agent-security-scanner-mcp](https://github.com/sinewaveai/agent-security-scanner-mcp) | 代码/MCP/依赖幻觉扫描 MCP | 官方 npm `agent-security-scanner-mcp@4.5.10` | CLI help 通过；MCP initialize/tools/list 成功（23 tools） |
| [google/mantis](https://github.com/google/mantis) | Agentic SAST Skills | 完整克隆 + 上游零依赖完整性测试 | `test_skills_integrity.py`：7 tests OK；真实审计/PoC/补丁需模型与隔离 |
| [agentgg-dev/agentgg](https://github.com/agentgg-dev/agentgg) | Agentic SAST CLI | 官方 npm `agentgg@0.1.29` | `--version/--help` 通过；BYOK 审计结果需人工验证 |
| [nealbridges/VulnHunter](https://github.com/nealbridges/VulnHunter) | 漏洞狩猎 Skills + 修复 venv | 完整克隆；`install.cmd` 重定向到仓库内 `.installed-skills` | Skill 暂存与 `jsonschema/graphify` 导入通过；不写全局 Agent 目录 |
| [GH05TCREW/pentestagent](https://github.com/GH05TCREW/pentestagent) | AI 渗透 Agent 核心 | Python 3.12 editable install | 原生核心/CLI 冒烟；Docker/Kali profile 未配置，不主动攻击 |
| [cyberark/FuzzyAI](https://github.com/cyberark/FuzzyAI) | LLM API Fuzzing/越狱 | Python 3.11 editable install（兼容上游 torch/numpy 钉版） | `fuzzyai --help`；真实 Fuzz 需授权端点/Key 或 Ollama |
| [GitHubSecurityLab/seclab-taskflow-agent](https://github.com/GitHubSecurityLab/seclab-taskflow-agent) | 安全任务流 Agent/MCP 框架 | Python 3.12 editable install | CLI 冒烟；真实任务流需 Copilot SDK/授权或模型凭据 |

> 安全边界：以上工具的自动扫描/红队/Fuzzing 只允许针对本地仓库、本机配置、CTF/靶场或用户自有且已授权的系统。本轮没有配置模型 Key，没有启动 Docker/WSL/Kali 重型攻击后端。

## 3. 仅入清单的 31 个仓库（mode=reference）

按原因分组（部署策略、star 快照见 `manifest.json`）：

- **需 Docker / 专用运行时**：[andyzorigin/cybench](https://github.com/andyzorigin/cybench)（题目环境 1.1GB Docker）、[FishCodeTech/ctf-agent-benchmark](https://github.com/FishCodeTech/ctf-agent-benchmark)（docker-compose）、[DominicBreuker/stego-toolkit](https://github.com/DominicBreuker/stego-toolkit)（Docker 镜像）、[weirdmachine64/GhidraGPT](https://github.com/weirdmachine64/GhidraGPT)（Ghidra 插件）
- **需重量级构建链 / 未在本机构建**：[S1N6H/pentest-harness](https://github.com/S1N6H/pentest-harness)（TS 大工程）、[0Chencc/CTFCrackTools](https://github.com/0Chencc/CTFCrackTools)（Tauri）、[HoshinoSuzumi/CTFever](https://github.com/HoshinoSuzumi/CTFever)（Nuxt/pnpm）、[guyoung/CaptfEncoder](https://github.com/guyoung/CaptfEncoder)（Electron，2023 后未更新）、[sai2fast/zword](https://github.com/sai2fast/zword)（Rust；且该仓库创建 18 天即 6.4k star，未审计）
- **旧项目 / Linux 向，未安装**：[JohnHammond/katana](https://github.com/JohnHammond/katana)（angr，2024 后停更）、[ChrisTheCoolHut/Zeratool](https://github.com/ChrisTheCoolHut/Zeratool)、[6u661e/CTF-RSA-tool](https://github.com/6u661e/CTF-RSA-tool)（sage 依赖，2020 后未更新）、[heimao-box/pwnpasi](https://github.com/heimao-box/pwnpasi)（Linux 向 PWN 框架）
- **仅文档 / 清单 / 说明**：[DaoYiSec/SecSkills](https://github.com/DaoYiSec/SecSkills)、[insidetrust/awesome-ai-pentest](https://github.com/insidetrust/awesome-ai-pentest)、[Yeti-791/Awesome-Offensive-AI-Agentic-Landscape](https://github.com/Yeti-791/Awesome-Offensive-AI-Agentic-Landscape)、[ctf-wiki/ctf-tools](https://github.com/ctf-wiki/ctf-tools)、[devploit/awesome-ctf-resources](https://github.com/devploit/awesome-ctf-resources)、[Yeti-791/TSecBench](https://github.com/Yeti-791/TSecBench)、[cyber-arena-ai/cyber-arena](https://github.com/cyber-arena-ai/cyber-arena)（静态站）
- **仅发行 Release 二进制**：[Byxs20/PuzzleSolver](https://github.com/Byxs20/PuzzleSolver)（仓库只有 README + 图片）
- **AI 任务流参考库**：[GitHubSecurityLab/seclab-taskflows](https://github.com/GitHubSecurityLab/seclab-taskflows)（YAML 示例，配合已部署的 taskflow-agent）
- **待许可的重型 AI 渗透/攻击面平台（`heavy-isolated`，未安装/未启动）**：[usestrix/strix](https://github.com/usestrix/strix)（Docker+Caido+LLM）、[vxcontrol/pentagi](https://github.com/vxcontrol/pentagi)（Docker Compose 多 Agent）、[0x4m4/hexstrike-ai](https://github.com/0x4m4/hexstrike-ai)（Kali/Linux 150+ 工具）、[samugit83/redamon](https://github.com/samugit83/redamon)（Kali 沙箱/攻击面图/人工批准）、[pikpikcu/airecon](https://github.com/pikpikcu/airecon)（Ollama+Kali Docker）、[BaaRai/ARTEX](https://github.com/BaaRai/ARTEX)（增长异常，先做供应链审计）、[BitterSecurity/Decepticon](https://github.com/BitterSecurity/Decepticon)（自主攻击 Agent，需隔离靶场）
- **待工具链/授权的 AI 审计/Fuzz 项目（`toolchain-pending`）**：[OWASP/Xpsd](https://github.com/OWASP/Xpsd)（官方推荐 Docker；原生需 Go 1.25+、ast-grep、Copilot/LLM 授权）、[Invicti-Security/brainstorm](https://github.com/Invicti-Security/brainstorm)（ffuf + Ollama；无 LICENSE 且停更）

## 4. 复现部署

前置：Git、`uv`、Node/npm。Python 3.12 可由 uv 自动获取或本机已装。

```powershell
python scripts/deploy.py list      # 查看 59 个仓库与策略
python scripts/deploy.py all       # 克隆/取工件 + 安装 + 冒烟测试（仅 mode=deploy 的 28 个）
python scripts/deploy.py status    # 查看 reports/status.json 摘要
python scripts/deploy.py test KryptSec/oasis   # 只跑单个仓库
python scripts/deploy.py test highflame-ai/ramparts sinewaveai/agent-security-scanner-mcp
```

`clone=none` 的 PyPI/Release 工件项目不会拉取完整源码；`clone=npm` 会在 vendor 目录生成最小 `package.json` 并安装官方 npm 包。重型 `heavy-isolated` 项目是 `mode=reference`，不会被 `deploy.py all` 安装。

每个仓库的安装/测试命令在 `scripts/steps.json`，可单独调整。

### 本机遇到的网络问题与处理（如实记录）

- 本机访问 `github.com:443` 间歇性超时/重置，`git clone` 多次失败；`api.github.com` 与 `codeload.github.com` 可用。
- 因此部分仓库改用 GitHub API 逐个文件下载到 `vendor/<owner>__<name>/`（不保留 `.git`）。受影响：BoxPwnr、CTFKnow、MobileRE-Skill、open-reverselab、communitytools、AboutSecurity、Des-CTF-Knowledge。
- 非 git 克隆导致 BoxPwnr 的 `hatch-vcs` 取不到版本，用 `SETUPTOOLS_SCM_PRETEND_VERSION=0.1.0` 解决。
- Des-CTF-Knowledge 的 `RETRIEVAL-INDEX.json`（37MB）多次下载截断，最终用其自带的 `tools/build_core_index.py` 从 `CORE-NODES.jsonl` 本地重建（结果 39MB，节点/关系数与上游 README 一致）。
- 这些属于**本机网络环境**问题，不代表上游仓库本身有问题；在 GitHub 访问正常的机器上 `deploy.py` 的 git clone 路径可直接使用。

## 5. 已知问题与失败项说明

| 项 | 现象 | 原因 / 归因 | 处理 |
|---|---|---|---|
| RocketMaDev/pwndbg-mcp | 旧记录中的 unicorn 构建失败在本轮依赖解析下未复现；`uv sync`/import 通过 | Windows 仅能验证 Python 侧安装；真实 pwndbg 调试仍需 Linux + gdb + pwndbg | 标记为“Windows 依赖通过，完整运行时受限” |
| 0ca/BoxPwnr | 启动报 `No module named 'termios'` | `pty`/`termios` 仅 Unix 有 | 未修复，需 WSL/Linux |
| open-reverselab | 最终 1 条失败：`# pass 5` 断言失败；`kb/` submodule 未初始化 | Node v26 的 `node --test` 输出改为 `ℹ pass 5`/勾号；`kb/` 为未拉取 submodule | 环境/上游测试格式差异，非业务代码缺陷；当前 783 passed / 18 skipped / 1 failed |
| IDACLI | 3 条失败：保留文件名 / stdout 捕获 | Windows 平台行为差异 | 未修复 |
| communitytools | skill_linter 报 SINGLE_OWNER / LINK 违规 | 部分 LINK 指向未拉取的 `projects/`；另有上游自身违规 | 仅记录 |
| MobileRE-Skill | 安装时 frida/frida-tools 版本约束冲突 | requirements 钉 `frida<17`，新版 frida-tools 要求 `frida>=17.26` | uv 自动解析到 frida 16.7.19 + frida-tools 13.7.1，可用 |
| verialabs/ctf-agent | 默认安装后 `ImportError: OpenAIModel removed in Pydantic AI V2` | 上游未锁定 pydantic-ai 版本 | 钉 `pydantic-ai[bedrock,openai,google]<2` 后 CLI 正常 |

## 6. 目录结构

```
.
├── AGENTS.md            # Agent 调用总入口（路由表、MCP 配置、命令）
├── README.md            # 本文件
├── manifest.json        # 59 仓库清单、deployment_class 与策略
├── scripts/
│   ├── deploy.py        # 部署脚本（list/status/all/clone/install/test；支持 full/sparse/npm/none、artifacts、env）
│   ├── steps.json       # 每仓库安装/冒烟命令
│   └── mcp_smoke.py     # 通用 MCP stdio 冒烟测试
├── reports/status.json  # 钉定 commit、返回码与测试结论
└── vendor/              # 第三方仓库、npm/PyPI 环境与 Release 工件（不入库）
```

## 7. 免责与使用边界

- 所有第三方项目仅在做**已授权**的 CTF 比赛、靶场、自有资产的测试时使用；不要用于未授权目标。各工具自身的使用条款以各上游仓库为准。
- `manifest.json` 中首轮 star 数是 2026-12-25 的快照，AI 漏洞发现扩展为 2026-12-27 核验/调研快照；README 中的“名次/战绩”类描述（如 ctf-agent 自述 BSidesSF 2026 第一）为上游自述，本项目未独立核实。
- 本仓库未对第三方代码做全面安全审计；`sai2fast/zword`、`BaaRai/ARTEX` 等新建即高 star/高增长仓库仅登记或隔离，未在审计前接入主 MCP/真实目标。
- AI 自动渗透、Fuzzing、红队和主动扫描能力只能用于本地仓库、CTF/靶场、自有系统或已书面授权的目标；重型 Docker/WSL/Kali/Ollama 后端未获用户单独许可前不部署、不启动。
