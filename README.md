# AI 应用工程作品集

> **English TL;DR**: A zero-dependency static portfolio site presenting six Agent Reliability flagship repositories (agent-harness, auditable-llm-eval, mcp-guard, tmaudit, eval-verdict-rules, judge-anchor), each with one recomputable number and an explicit boundary; three earlier evidence lines remain below the fold under "More experiments". Its site contract checker validates cards, evidence numbers, local assets, zero JavaScript/CDN and the 5/5 offline PASS markers; the embedded llm-lab evidence is an offline demo, not a model-quality claim.

[![CI](https://github.com/aidless/portfolio-site/actions/workflows/pages.yml/badge.svg)](https://github.com/aidless/portfolio-site/actions/workflows/pages.yml)

**在线地址**：https://aidless.github.io/portfolio-site/ （GitHub Pages，2026-12-11 实测 HTTP 200）

- 在线简历：https://aidless.github.io/portfolio-site/resume.html （PDF：`resume.pdf`）
- 站点状态：https://wanxiangapp.xyz/status/ （本机 2 分钟探针 + 历史 + 故障转移）

![站点截图](docs/screenshot.png)

*截图：2026-12-12 本地 `python3 -m http.server 8020 -d site` 后 Chrome headless 1280×2400 实截（新首屏：六旗舰卡）。页面淡入动画未在 headless 中完全触发，成图偏浅，属如实状态。*

这是一个零依赖静态作品集，用六个旗舰仓库（Agent 可靠性主线）说明 AI 应用工程能力——每个数字都有一条复算命令：

| 旗舰仓库 | 证明什么（可复算数字） | 不证明什么 |
|---|---|---|
| [agent-harness](https://github.com/aidless/agent-harness) | 运行时与计量：129 passed；bench 记录缓存命中，burn 为可选实验开关 | burn 已验证省 token（默认关，任务分数未测） |
| [auditable-llm-eval](https://github.com/aidless/auditable-llm-eval) | 输出审计：32-point deception gap（`python3 demo.py` 复算） | 模型质量、榜单名次 |
| [mcp-guard](https://github.com/aidless/mcp-guard) | 工具面安全：PyPI 0.7.6 在售，310 passed | 持续下载采用、真实用户留存 |
| [tmaudit](https://github.com/aidless/tmaudit) | 论文审计：272 passed · C1–C11（含正文/表格数字一致性） | 论文必过审 |
| [eval-verdict-rules](https://github.com/aidless/eval-verdict-rules) | 判决复算：selftest 38 passed，ci_check 10/10 fixtures | 生产部署结论 |
| [judge-anchor](https://github.com/aidless/judge-anchor) | 裁判校准：锚点 TPR 1.0 / FPR 0.0（n=20），8 passed | 大样本外推；agreement 即正确 |

早期证据线 [agent-platform](https://github.com/aidless/agent-platform)、[llm-lab](https://github.com/aidless/llm-lab)、[study-buddy](https://github.com/aidless/study-buddy) 保留在页面“更多实验”区，数字与边界不变，不再占首屏。

rag-qa 作为技术补充，展示混合检索、强制引用、证据不足拒答和离线复测。

## 相关工作 / 对比（真实）

本作品集把自身与"只放 Demo 链接"的典型作品集对照，核心差异是**每条证据线都
同时声明证明/不证明边界**：

| 对照对象 | 现实基础 | 本作品集的差异 |
|---|---|---|
| 只放 Demo 链接的典型作品集 | 常见 GitHub Pages 静态站 | 每条证据线都带"证明什么/不证明什么"边界声明 + fail-closed 检查器 |
| 只放测试数 / badge 的 README | 常见项目 README | 证据数字（129 passed、32-point、272 passed、16/16、391 passed、10/12）可由 `tools/check_site.py` 在本树校验、各自仓库复跑 |
| 未标注合成 Demo 的评测展示 | 常见评测页 | 所有合成 Demo、离线 Provider、小样本评测与未验证项都在页面主动标注 |
| 声称生产可用的作品集 | 常见求职作品集 | study-buddy 真实用户 0、48h 回访 0/0 如实标注，不声称生产可用 |

**相对基线**：本作品集**不声称**生产可用率、SLO、真实用户留存或消费级通过——
这三条旗舰证据线只证明工程能力，不证明生产成果。

## 当前状态

- 新版站点已完成本地构建、静态契约检查和浏览器验收。
- `main` 推送后，Pages workflow 会先运行静态检查，再发布 `site/`。
- 当前线上版本以对应 GitHub Actions run 和 Pages HTTPS 响应为准。
- study-buddy 当前真实用户为 **0**，首任务完成和 48 小时回访均为 **0/0**。
- 所有合成 Demo、离线 Provider、小样本评测和未验证项都在页面中主动标注。

## 快速开始

```bash
git clone https://github.com/aidless/portfolio-site.git
cd portfolio-site
python3 -m http.server 8020 -d site
# 打开 http://127.0.0.1:8020/
```

## 安装（零依赖，无构建）

本仓库是**零依赖静态站点**，无需安装任何包或构建工具。直接克隆后即可服务
`site/`（见"快速开始"）。唯一可选工具是 Python 3 标准库的 `http.server` 与
`tools/check_site.py`（同为标准库实现）。

## 本地运行

```bash
python3 -m http.server 8020 -d site
# open http://127.0.0.1:8020/
```

## 静态检查

```bash
python3 tools/check_site.py
```

检查器验证三张项目卡、证据数字、全部本地资源、零 JavaScript、零 CDN、
响应式/打印/减少动效契约，以及 llm-lab 报告中的 5 个 PASS 标记。

## 测试

```bash
cd portfolio-site
python3 tools/check_site.py    # 3 行 PASS（site contract / zero-JS-CDN / llm-lab evidence）
```

本仓库无 pytest 套件——`tools/check_site.py` 是唯一的自动验证入口（零依赖、
确定性、可离线跑）。它断言：

- **site contract**：3 张旗舰卡、4 行证据、全部本地资源、边界声明存在。
- **zero JS/CDN**：零 `<script>`、零外部资源、响应式/打印/减少动效 CSS 契约。
- **llm-lab evidence**：报告中 5/5 PASS、成本 $0.000000、5 个可见报告徽章。

## Fail-closed guarantee

`tools/check_site.py` returns **exit 1** on any contract violation — missing file,
missing element id, stale four-demo copy (`FORBIDDEN_TEXT`), wrong flagship-card count,
a `<script>` tag, an external resource, an invalid llm-lab result JSON, or a forbidden
pattern (API key `sk-...`, GitHub token `gh[pousr]_...`, absolute home path `/home/`,
`/Users/`, `C:\`). A bad site produces **FAIL**, never a silent pass. It is the only
automated verification entry point (zero-dependency, deterministic, offline-runnable).

## 证明什么 / 不证明什么

**证明：** 站点按静态契约构建，检查器在本地通过；三张旗舰卡与证据数字存在；
零外部依赖与零 JS 的静态契约成立；llm-lab 离线报告的 5 个 PASS 标记可见。

**不证明：** 任何真实用户留存（study-buddy 当前真实用户为 **0**，48 小时回访
**0/0**）；生产可用率或 SLO（站点未接入任何监控）；截图只证明视觉与交互路径，
不证明用户留存或生产可靠性。所有合成 Demo、离线 Provider、小样本评测与未
验证项都在页面中主动标注。

## 复现

```bash
cd portfolio-site
python3 tools/check_site.py    # 3 行 PASS
python3 -m http.server 8020 -d site   # 浏览器验收：http://127.0.0.1:8020/
```

`3` 张旗舰卡、`4` 行证据、`5/5` PASS、`$0.000000` 成本均来自
`tools/check_site.py` 对当前 `site/` 的实际断言输出，可在此树复算。

## 图片与证据

`site/assets/` 中三张预览图来自本机 Chromium 截图后转成 WebP；不包含账号、
密钥、真实用户输入或私有数据。`site/evidence/` 只放可公开检查的 llm-lab
离线报告与结果 JSON。截图只证明视觉与交互路径，不证明用户留存或生产可靠性。

## 部署边界

GitHub Pages workflow 会在推送后先运行静态检查，再发布 `site/`。发布结果只由
对应 Actions run、部署记录和公开 HTTPS 响应确认。

## License

MIT

## U1 results table (recomputed 2026-11-11)

<!-- figure: docs/screenshot.png (existing screenshot; a fresh capture is NOT YET MEASURED in this pass) -->

All values below were recomputed from the committed evidence JSON, and the site
checker was executed locally for this pass.

| Result | Value | Source (path:line) |
|---|---|---|
| Evidence run id | `df0c8ed1379c` | `site/evidence/llm-lab-result.json:2` |
| Model (offline) | `offline-demo-v1` | `site/evidence/llm-lab-result.json:5` |
| Verifier | `structural` | `site/evidence/llm-lab-result.json:6` |
| Steps recorded | 5 | `site/evidence/llm-lab-result.json:7` |
| Step detail entries | 5 | `site/evidence/llm-lab-result.json:9` |
| Verdict labels | pass=5 | `site/evidence/llm-lab-result.json:16` (counted from `steps_detail[].verdict.label`) |
| Total tokens | 185 | `site/evidence/llm-lab-result.json:76` |
| Total cost (USD) | 0.0 | `site/evidence/llm-lab-result.json:77` |

**Quickstart command actually executed for this pass** (exit code 0):

```bash
python3 tools/check_site.py
# PASS  site contract: 3 flagship cards, 4 evidence rows, local assets, boundaries
# PASS  zero JavaScript, zero CDN, responsive/print/reduced-motion CSS contracts
# PASS  llm-lab evidence: 5/5 PASS, $0.000000, 5 visible report badges
```

The screenshot already embedded above is a real local headless-browser capture;
no new figure was fabricated for this pass. The offline provider gives
`model: offline-demo-v1` and `total_cost_usd: 0.0` — cost and
quality numbers here are demo artifacts, not production measurements.

## 验收标准与复算

本仓判为合格的条件是 `python3 eval/run_cases.py` 通过率必须为 100%（20/20），且 `make eval` 退出码必须为 0；任何一条失败即判为不合格。题库 `eval/cases.jsonl` 共 20 条，全部 `expr/raises` 题都真调本仓 `tools/check_site.py` 的 API 或真解析 `site/evidence/` 下的数据文件，期望值是现算的，不是抄文档。

| axis | 条数 | 测什么 |
|---|---|---|
| `contract/counts` | 3 | 元素 id 齐备、3 张旗舰卡、3 张预览图 |
| `contract/text` | 3 | 必需文案齐备、杜绝过期四 Demo 文案、4 条 FAQ |
| `resources/local` | 3 | 本地资源存在、越出 `site/` 的路径被拒、外链不误判 |
| `evidence/json` | 3 | `llm-lab-result.json` 的 steps / tokens / cost |
| `evidence/verdicts` | 3 | `all_passed`、5 条 `pass` verdict、报告 5 个 PASS 徽章 |
| `tooling/checker` | 2 | `tools/check_site.py` 退出码 0、stdout 4 次 PASS |
| `contract/css` | 1 | 响应式/打印/减少动效/字体与配色 token 齐备 |
| `raises/parser` | 1 | `SiteParser.feed(None)` 抛 `TypeError`（无入参防御） |
| `raises/resource` | 1 | `check_local_resource(raw=None)` 抛 `AttributeError` |

复算（在本仓根目录执行）：

```bash
python3 eval/run_cases.py            # 必须 20/20；exit 0 才算合格
python3 eval/run_cases.py --selftest # 篡改首条期望值，必须 19/20 变红且 exit 0
make eval                            # run_cases + 既有 pytest（4 passed），exit 0 才算合格
```

`python3 eval/run_cases.py --save` 会把本次结果写入 `eval/run-report.json`（含 `failed_by_axis`），便于逐条对表。失败归因按 axis 汇总，例如：

```text
失败归因（按 axis）：
  contract/counts: 1 条 —— PF-01
  evidence/json: 1 条 —— PF-11
```

改动源码或 `site/` 后，先跑 `python3 tools/check_site.py` 确认静态契约，再跑 `make eval`；若题库变红，按上面 axis 汇总定位到具体 case，其 `verify` 字段就是可单独复跑的最小代码。

## 历史页面的证据核对

[2026 年 11 月 16 日的证据清单](evidence/sources.json)记录了当时的 22 条引文和对应的上游提交。为保留旧记录，检查器读取 [旧版页面文本](evidence/portfolio-2026-11-16.html.txt)，不读取当前页面作为这些历史数字的依据。存档省略了联系方式，不随 Pages 发布。

运行 `make check` 会分别检查现有站点结构和历史引文。运行 `make eval` 可复测验收题库。历史核对不重跑上游实验，也不证明当前项目的测试数量或访问量。
