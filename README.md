# ctf-ai-arsenal

把 38 个 GitHub 上的 CTF / 安全 AI 项目（自主解题 Agent、Agent Skills 技能包、逆向 MCP、基准评测、经典 CTF 工具）整合成一个可部署、可复现的统合工具包。
面向的客户端：Claude Code / Codex / 其他支持 MCP 与 Agent Skills 的 AI Agent。Agent 侧的使用入口见 [AGENTS.md](AGENTS.md)。

> 本仓库只包含**整合层**（清单、部署脚本、冒烟测试、文档）。
> 第三方项目不入库，由 `scripts/deploy.py` 拉到 `vendor/`（已 `.gitignore`）；各项目版权与许可证归各自上游所有。

- 调研快照日期：2026-12-25（star 数为 GitHub API 当时的数值）
- 本机部署与测试日期：2026-12-26
- 部署环境：Windows（Git Bash）· uv 0.11.7 · Node 24.15 · Python 3.12（各仓库独立 venv）· 无 Docker / 无 WSL

## 1. 结果总览

| 维度 | 数量 |
|---|---|
| 调研收录仓库（`manifest.json`） | 38 |
| 本机部署（克隆 + 安装 + 冒烟测试） | 17 |
| 冒烟通过 | 13 |
| 冒烟部分通过（有可解释的失败项） | 3 |
| 冒烟失败（Windows 平台限制） | 1 |
| 仅入清单（重依赖 / 需 Docker / 仅文档） | 21 |

逐仓库结论（含钉定的上游 commit）见 [reports/status.json](reports/status.json)。

## 2. 已部署的 17 个仓库与测试结果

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
| [RocketMaDev/pwndbg-mcp](https://github.com/RocketMaDev/pwndbg-mcp) | Pwn MCP | **失败**：uv sync 构建 unicorn 报 WinError 2 | 未执行 | `pwntools → unicorn` 在 Windows 无可用轮子 |

## 3. 仅入清单的 21 个仓库（mode=reference）

按原因分组（部署策略、star 快照见 `manifest.json`）：

- **需 Docker / 专用运行时**：[andyzorigin/cybench](https://github.com/andyzorigin/cybench)（题目环境 1.1GB Docker）、[FishCodeTech/ctf-agent-benchmark](https://github.com/FishCodeTech/ctf-agent-benchmark)（docker-compose）、[DominicBreuker/stego-toolkit](https://github.com/DominicBreuker/stego-toolkit)（Docker 镜像）、[weirdmachine64/GhidraGPT](https://github.com/weirdmachine64/GhidraGPT)（Ghidra 插件）
- **需重量级构建链 / 未在本机构建**：[S1N6H/pentest-harness](https://github.com/S1N6H/pentest-harness)（TS 大工程）、[0Chencc/CTFCrackTools](https://github.com/0Chencc/CTFCrackTools)（Tauri）、[HoshinoSuzumi/CTFever](https://github.com/HoshinoSuzumi/CTFever)（Nuxt/pnpm）、[guyoung/CaptfEncoder](https://github.com/guyoung/CaptfEncoder)（Electron，2023 后未更新）、[sai2fast/zword](https://github.com/sai2fast/zword)（Rust；且该仓库创建 18 天即 6.4k star，未审计）
- **旧项目 / Linux 向，未安装**：[JohnHammond/katana](https://github.com/JohnHammond/katana)（angr，2024 后停更）、[ChrisTheCoolHut/Zeratool](https://github.com/ChrisTheCoolHut/Zeratool)、[6u661e/CTF-RSA-tool](https://github.com/6u661e/CTF-RSA-tool)（sage 依赖，2020 后未更新）、[heimao-box/pwnpasi](https://github.com/heimao-box/pwnpasi)（Linux 向 PWN 框架）
- **仅文档 / 清单 / 说明**：[DaoYiSec/SecSkills](https://github.com/DaoYiSec/SecSkills)、[insidetrust/awesome-ai-pentest](https://github.com/insidetrust/awesome-ai-pentest)、[Yeti-791/Awesome-Offensive-AI-Agentic-Landscape](https://github.com/Yeti-791/Awesome-Offensive-AI-Agentic-Landscape)、[ctf-wiki/ctf-tools](https://github.com/ctf-wiki/ctf-tools)、[devploit/awesome-ctf-resources](https://github.com/devploit/awesome-ctf-resources)、[Yeti-791/TSecBench](https://github.com/Yeti-791/TSecBench)、[cyber-arena-ai/cyber-arena](https://github.com/cyber-arena-ai/cyber-arena)（静态站）
- **仅发行 Release 二进制**：[Byxs20/PuzzleSolver](https://github.com/Byxs20/PuzzleSolver)（仓库只有 README + 图片）

## 4. 复现部署

前置：Git、`uv`、Node/npm。Python 3.12 可由 uv 自动获取或本机已装。

```bash
python scripts/deploy.py list      # 查看 38 个仓库与策略
python scripts/deploy.py all       # 克隆 + 安装 + 冒烟测试（仅 mode=deploy 的 17 个）
python scripts/deploy.py status    # 查看 reports/status.json 摘要
python scripts/deploy.py test KryptSec/oasis   # 只跑单个仓库
```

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
| RocketMaDev/pwndbg-mcp | `uv sync` 失败，unicorn 构建 `WinError 2` | Windows 上 `pwntools → unicorn` 构建问题；且运行时需 Linux + pwndbg | 未修复，标记为 Windows 不可用 |
| 0ca/BoxPwnr | 启动报 `No module named 'termios'` | `pty`/`termios` 仅 Unix 有 | 未修复，需 WSL/Linux |
| open-reverselab | 2 条失败：`kb/` missing；`# pass 5` 断言失败 | ① `kb/` 为未拉取的 git submodule；② 测试断言 `node --test` 旧输出格式，Node 24 输出改为 `ℹ pass 5` | 环境原因，非代码缺陷 |
| IDACLI | 3 条失败：保留文件名 / stdout 捕获 | Windows 平台行为差异 | 未修复 |
| communitytools | skill_linter 报 SINGLE_OWNER / LINK 违规 | 部分 LINK 指向未拉取的 `projects/`；另有上游自身违规 | 仅记录 |
| MobileRE-Skill | 安装时 frida/frida-tools 版本约束冲突 | requirements 钉 `frida<17`，新版 frida-tools 要求 `frida>=17.26` | uv 自动解析到 frida 16.7.19 + frida-tools 13.7.1，可用 |
| verialabs/ctf-agent | 默认安装后 `ImportError: OpenAIModel removed in Pydantic AI V2` | 上游未锁定 pydantic-ai 版本 | 钉 `pydantic-ai[bedrock,openai,google]<2` 后 CLI 正常 |

## 6. 目录结构

```
.
├── AGENTS.md            # Agent 调用总入口（路由表、MCP 配置、命令）
├── README.md            # 本文件
├── manifest.json        # 38 仓库清单与策略
├── scripts/
│   ├── deploy.py        # 部署脚本（list/status/all/clone/install/test）
│   ├── steps.json       # 每仓库安装/冒烟命令
│   └── mcp_smoke.py     # 通用 MCP stdio 冒烟测试
├── reports/status.json  # 钉定 commit 与测试结论
└── vendor/              # 第三方仓库（不入库）
```

## 7. 免责与使用边界

- 所有第三方项目仅在做**已授权**的 CTF 比赛、靶场、自有资产的测试时使用；不要用于未授权目标。各工具自身的使用条款以各上游仓库为准。
- `manifest.json` 中的 star 数是 2026-12-25 的快照；README 中的"名次/战绩"类描述（如 ctf-agent 自述 BSidesSF 2026 第一）为上游自述，本项目未独立核实。
- 本仓库未对第三方代码做安全审计，尤其 `sai2fast/zword` 等新建即高 star 的仓库仅登记未部署。
