# 五问：portfolio-site（2026-12-04）<!-- 来源: 系统日期 `date -Iseconds` → `2026-12-04T22:44:10-08:00` -->

题面：`.agent-memory/prompts/five-questions.md`（唯一载体）。本轮**只审不改**：不修改项目源码/数据/配置，不 commit，不 push；探针全部在 `/tmp` 临时目录内对 `site/` 的**副本**操作，项目文件零写入（`git -C portfolio-site status --porcelain` → 无输出，命令输出）。
底物：`git -C portfolio-site rev-parse HEAD` → `3dbc44c8fd8615f1f32b3ca14dac5c2102b4fb58`；`git -C portfolio-site log -1 --oneline` → `3dbc44c ci: 让 PR 检查真正跑测试（compileall 阻断 + pytest 阻断 + PYTHONPATH），并加零依赖仓库卫生测试`（命令输出）。机器层基线 `.agent-memory/five-questions/portfolio-site.md`（登记级别 auto，`4 个源文件 / 560 行`）本轮升级为 full。
采样口径：底物是**零依赖静态站点 + Python 检查器/题库**，无运行时服务，故「性能」按检查器/题库/测试三条命令的墙钟与峰值内存计，「并发」按共享可变状态与子进程调用计，「权限」按写盘路径计。

verifier（本轮实跑；下列每行数字均附命令或路径作为 source）：

- `python3 scripts/resource-guard.py --check` → **`EXIT=2`**（命令输出，无 stdout）；`python3 scripts/resource-guard.py --once --json` → `"level":"crit"`，`reasons[0].text` = `/ 已用 95.89% > 95.0%且只剩 18.91G < 20.0G`，`"cpu_idle_pct":31.21`，`"mem_avail_gb":4.64`，`"cpu_temp":76.375`，`"fan_rpms":[3061,3703]`，`"gpu_mem_free_pct":99.76`（`scripts/resource-guard.py` 输出）。据此本轮全部命令 `nice -n 10` + `timeout`，探针产物只落 `/tmp` 且用完即删（实测最大产物为 `site/` 副本，`< 1 MB`，`du -sh site` 级别，未落项目内）。
- `nice -n 10 timeout 60 python3 tools/check_site.py` → 三行 `PASS`（`PASS  site contract: 3 flagship cards, 4 evidence rows, local assets, boundaries` / `PASS  zero JavaScript, zero CDN, responsive/print/reduced-motion CSS contracts` / `PASS  llm-lab evidence: 5/5 PASS, $0.000000, 5 visible report badges`），`CS_EXIT=0`（命令输出）。
- `nice -n 10 timeout 60 python3 eval/run_cases.py` → `20/20 cases passed`，`RC_EXIT=0`（命令输出）。
- `nice -n 10 timeout 60 python3 eval/run_cases.py --selftest` → `19/20 cases passed` + `失败归因（按 axis）：contract/counts: 1 条 —— PF-01` + `SELFTEST: 期望变红`；真实退出码 `ST_EXIT=0`（命令输出，`>/dev/null 2>&1; echo $?`）。**注意语义**：`eval/run_cases.py:154-155` 在 selftest 正确变红时返回 `0`、全绿时返回 `3`，与文件头 `:14` 声明的「0 全过 / 1 有失败 / 2 题库本身有问题」不一致（见 5.4）。
- `nice -n 10 timeout 120 python3 -m pytest -q tests` → `8 passed in 0.45s`，`PT_EXIT=0`（命令输出）。
- 基线墙钟（`/usr/bin/time -f 'wall=%e s user=%U sys=%S maxrss=%M KB'`）：`check_site wall=0.05 s user=0.04 sys=0.00 maxrss=13928 KB`；`run_cases wall=0.24 s user=0.20 sys=0.03 maxrss=15816 KB`；`pytest wall=4.98 s user=4.01 sys=0.79 maxrss=210868 KB`（命令输出）。
- 规模：`find . -name '*.py' -not -path './.git/*' -not -path '*/__pycache__/*' -print0 | xargs -0 wc -l | tail -1` → `560 total`（命令输出）；分项 `tools/check_site.py 249`、`eval/run_cases.py 160`、`tests/test_repo_hygiene.py 70`、`tests/test_check_site.py 81`（`wc -l` 输出）；`eval/cases.jsonl` → `20` 行（`wc -l` 输出）。
- 环境：`python3 -V` → `Python 3.12.3`；`python3 -m pytest --version` → `pytest 7.4.4`（命令输出）；CI 用 `python-version: "3.11"`（`.github/workflows/pr-checks.yml:19`）。

---

## 1. 把这段代码的性能提升 100 倍（题面 `.agent-memory/prompts/five-questions.md:29`）

**裁决：不采纳（本轮只审不改；实测提升 0 倍，且 100 倍目标与底物量纲不匹配）。** 证据：`git -C portfolio-site status --porcelain` 无输出（命令），未改任何代码；基线见 verifier 三条 `time` 输出。

- 最重路径基线：`pytest` `wall=4.98 s user=4.01 sys=0.79 maxrss=210868 KB`（命令输出）。其工作是 4 次子进程调起 `tools/check_site.py`（`tests/test_check_site.py:24-30` 每次 `subprocess.run([sys.executable, str(CHECKER)])`，`:46-50` 再跑一次做确定性比对）与一次 `site/` 全树 copytree（`tests/test_check_site.py:63-65`）。100 倍即约 `0.05 s`（由 `wall=4.98 s` 除以题面目标 `100`），已低于单次 CPython 解释器冷启动 + `shutil.copytree(site/)` 的成本，做不到。
- 最轻路径基线：`check_site` `wall=0.05 s`（命令输出），工作是一次 HTML 全量 parse + 6 个文件读 + 8 个 CSS token 子串查 + 1 个 JSON 解析（`tools/check_site.py:138-236`）；100 倍即 `0.5 ms`，低于解释器启动，做不到。
- 瓶颈依据（结构分析，非 profile）：`tools/check_site.py:171-185` 对 `parser.tags` 与 `parser.resources` 各做一次全量线性遍历，`eval/run_cases.py:104` 对 `doc` 模式整文件 `read_text` 后 `re.search`；无嵌套循环、无 I/O 重试。**本轮未跑 cProfile**（`resource-guard --check` 的 `EXIT=2` + 磁盘 `crit`，且 10 分钟时间纪律），故热点定位写「未测量」，不写成收益。
- 真实可达收益：本轮未实施优化，实测倍数 `0`（`git status` 无变更）。可做的常数级优化（`tools/check_site.py:171-185` 合并两次遍历、`tests/test_check_site.py:46-50` 用一次输出复用）**预计未测量**，不写为收益。

## 2. 删掉一半代码，同时保留所有功能（题面 `.agent-memory/prompts/five-questions.md:33`）

**裁决：不采纳（可证安全删除量为 0 行；560 行全部承担契约/题库/卫生断言）。** 证据：`wc -l` 与测试输出见 verifier；`git status --porcelain` 无输出（命令），没有删任何代码。

- 规模：`560 total` 行 Python（`wc -l` 输出），其中生产/工具 `409` 行（`tools/check_site.py 249` + `eval/run_cases.py 160`）、测试 `151` 行（`70` + `81`）（`wc -l` 输出）。
- 功能保全判据：`python3 -m pytest -q tests` → `8 passed in 0.45s`（命令输出）；`python3 eval/run_cases.py` → `20/20 cases passed`（命令输出）；未删测试、未改断言（`git status --porcelain` 无输出）。
- 死符号扫描：机器层基线已测「定义 9 个（函数/类），一次都没被引用的 0 个」（`.agent-memory/five-questions/portfolio-site.md:16`，2026-12-05T02:57:14Z 实测）；本轮逐个核对 `tools/check_site.py` 的 `fail`（`:106`，被 `:133,145,148,151,153,155,157,159,162,165,167,169,176,178,182,199,201,207,210,212,214,220,224,226,236` 调用）、`SiteParser.text`（`:101-103`，被 `:146,149` 用）、`eval/run_cases.py` 的 `die`（`:40`，被 `:48,57,60,62,66` 用）——无死代码。
- 重复代码：`eval/cases.jsonl` 的 20 条 `verify` 里 19 条各自重复同一段 5 行 `sys.path` 引导 + `import check_site` + `parser.feed(...)`（`eval/cases.jsonl` 第 1–18、20 行原文）。**这是可删的重复**（可抽成 `eval/_bootstrap.py` 或在 `run_case` 预置 `ns`），但删它会改 20 条题面、且 `eval/run_cases.py:88` 的 `ns` 语义随之变化，属于「改实现」而非本轮「只审不改」范围 → 进待办，不计入本轮删除量。保守可证安全删除量仍为 `0` 行。
- 另一处「看似冗余」但不可删：`tests/test_repo_hygiene.py` 与 `tests/test_check_site.py` 是 CI 绿的下限保证（`.github/workflows/pr-checks.yml:38-45` 注释「绿必须意味着至少一条断言真的跑过」），删测试凑数按题面 `.agent-memory/prompts/five-questions.md:36` 作废。

## 3. 找出所有潜在的边界条件和逻辑漏洞（题面 `.agent-memory/prompts/five-questions.md:37`）

**裁决：采纳（枚举六类，发现 6 条可复现真漏洞；本轮不修，列待办）。** 方法：按输入域 / 并发 / 失败注入 / 资源上限 / 时序 / 权限逐类扫；「所有」不可证，故只报可复现项与已查判据。探针脚本 `/tmp/pf_probe1.py`、`/tmp/pf_probe2.py`、`/tmp/pf_probe3.py`、`/tmp/pf_probe4.py`（本轮临时，非项目文件；对 `site/` 只读或操作 `tempfile.TemporaryDirectory()` 副本）。

**3.1 外链资源绕过「zero CDN」契约（输入域）— 真漏洞** — `tools/check_site.py:110-115`、`:243`
`check_local_resource` 对 `http`/`https`/有 `netloc` 的 URL 直接 `return`（`:114-115`），而 `main` 仍打印 `PASS  zero JavaScript, zero CDN`（`:243`）。
复现（`/tmp/pf_probe4.py`，把 `site/` 拷到临时目录、替换第一张预览图 `src` 为 `https://cdn.example.com/x.webp`，并同时 patch `SITE`/`INDEX`/`CSS` 三个模块常量）：
```
C) CDN img rc = 0
```
（命令输出；同一次运行还打印了 `PASS  zero JavaScript, zero CDN, responsive/print/reduced-motion CSS contracts`）。修法：`check_local_resource` 之外增加一条「`img`/`source`/`link`/`script` 的 URL 若为 http(s) 或协议相对（`//host`）则 `fail`」，或把 `PASS` 文案改成「no external CSS」。验证：同一替换必须 `rc=1` 且出现 `FAIL`。

**3.2 Windows 绝对路径泄漏检测漏单反斜杠（输入域）— 真漏洞** — `tools/check_site.py:57`
```python
"absolute home path": re.compile(r"(?:/home/|/Users/|[A-Za-z]:\\\\)"),
```
raw 串里的 `\\\\` 只匹配**两个**字面反斜杠，真实 Windows 路径 `C:\Users\me` 是单反斜杠。
复现（`/tmp/pf_probe1.py`）：
```
A) winpath single-backslash: 'C:\\Users\\me\\x' -> False
A2) winpath double-backslash: 'C:\\\\Users' -> True
A3) /home/ hit: True
```
（命令输出）。同一条 pattern 的 `sk-` 分支也漏裸前缀：`B) sk- bare: False` / `B2) sk-abc: True`（命令输出）。修法：`[A-Za-z]:\\`（单反斜杠）；`sk-` 改为 `sk-[A-Za-z0-9]{8,}` 并单独禁裸 `sk-` 出现在公开文件。验证：含 `C:\Users\me` 的 `site/index.html` 必须 `rc=1`。

**3.3 `data-label` 计数可被 HTML 注释满足（输入域）— 真漏洞** — `tools/check_site.py:158`
`html.count("data-label=") < 12` 是全文字串计数，注释里的 `data-label=` 同样计数。
复现（`/tmp/pf_probe4.py`：删掉全部真实 `data-label="…"`，在 `</body>` 前插入一个含 12 个 `data-label="x"` 的注释）：
```
G) data-label 全删+注释补 12 个 rc = 0
```
（命令输出）。修法：改用 `SiteParser` 在 `handle_starttag` 里统计带 `data-label` 的元素数（`tools/check_site.py:75-96` 已有 `tags` 列表）。验证：同一篡改必须 `rc=1`。

**3.4 非 UTF-8 站点文件抛裸异常而非 FAIL（失败注入）— 真漏洞** — `tools/check_site.py:138-139`、`:205`、`:222`
`read_text(encoding="utf-8")` 无 `try`；`main` 只对 `json.JSONDecodeError` 做了处理（`:206-207`）。
复现（`/tmp/pf_probe4.py`：副本 `index.html` 写 `b"\xff\xfe<html>"`）：
```
D) non-utf8 raised UnicodeDecodeError 'utf-8' codec can't decode byte 0xff in position 0
```
（命令输出）。CI 里表现为 traceback（退出码 1，与「FAIL 列表 + 1」不可区分），且 `tests/test_repo_hygiene.py` 只校验 `.json`/`.toml`/README，不覆盖 HTML 编码。修法：`read_text` 统一包 `UnicodeDecodeError` → `fail(errors, "...: not valid UTF-8")`。验证：上述输入必须输出 `FAIL` 行且 `rc=1`。

**3.5 题库 `doc` 模式空/缺正则恒真（输入域 / 失败注入）— 真漏洞** — `eval/run_cases.py:100-105`
`target, _, pattern = verify.partition("::")`；无 `::` 时 `pattern=""`，`re.search("")` 恒命中。
复现（`/tmp/pf_probe3.py`）：
```
E) doc 无 '::' 分隔 -> (True, '')
E2) doc 空正则 -> (True, '')
```
（命令输出）。即一条写错格式的 `doc` 题会**静默通过**，题库形同装饰（违反 `AGENTS.md` 第 8 条「门必须能失败」）。修法：`pattern` 为空或 `verify` 无 `::` 时 `die(...)`（exit 2）。验证：上述两条必须 exit 2。

**3.6 题库非法正则抛裸 `re.error`，绕过 exit 2 契约（失败注入）— 真漏洞** — `eval/run_cases.py:104`、`:14`
复现（`/tmp/pf_probe3.py`，`verify="README.md::([unclosed"`）：
```
F) doc 非法正则 raised error unterminated character set at position 1
```
（命令输出）。文件头 `:14` 声明「2 = 题库本身有问题」，实际是未捕获异常（traceback，退出码 1）。修法：`re.compile(pattern)` 包 `re.error` → `die(...)`。验证：该输入必须 exit 2 且打印 `[FATAL]`。

**已查无命中的类（给判据，不是「无需修改」）：**
- 并发：`tools/check_site.py` 与 `eval/run_cases.py` 均无共享可变全局状态、无线程/多进程；`grep -n 'global \|threading\|multiprocessing\|asyncio' tools/check_site.py eval/run_cases.py tests/*.py` → 无命中（命令输出）。唯一并发面是 `tests/test_check_site.py:24-30` 的子进程调用，属串行。
- 资源上限：`eval/run_cases.py:46-67` 一次读入全部题库（`20` 行，`wc -l` 输出）；`tests/test_repo_hygiene.py:21` 有 `MAX_FILES = 3000` 上限但**到限静默 return**（`:27-28`）——本树远未触限（`find . -type f -not -path './.git/*' | wc -l` 级别为几十个文件），记为潜在假绿，见 5.5。
- 时序：`tools/check_site.py` 无时间/日期依赖；`tests/test_check_site.py:46-50` 用两次运行比对 stdout 证明确定性（本轮 `pytest` `8 passed`，命令输出）。唯一时序风险是 `tests/test_check_site.py:24-30` 的 `subprocess.run` **无 `timeout=`**，检查器若挂死会挂死 CI（未复现，理由：检查器是纯本地读文件，无网络/无循环等待；仍列 5.6）。
- 权限：`tools/check_site.py` 只读 `site/`，不写盘（`grep -n 'write_text\|open(.*w\|unlink\|rmtree' tools/check_site.py` → 无命中，命令输出）；`eval/run_cases.py:136-139` 仅在显式 `--save` 时写 `eval/run-report.json`，`Makefile:5-7` 的 `make eval` 不带 `--save`；`eval/run_cases.py:90` 的 `exec` 只执行仓内 `eval/cases.jsonl`（注释已声明「题库是我们自己的文件」），本轮未发现外部输入进入 `exec` 的路径。
- 做不到：未做穷尽性证明（六类已枚举，6 条可复现漏洞见上）；未在真实浏览器里验 `site/` 的渲染与可访问性（本轮无 GUI 通道调用，静态契约由 `check_site.py` 代理）。

## 4. 假设你有无限时间，重新审视整个技术方案（题面 `.agent-memory/prompts/five-questions.md:41`）

**裁决：采纳 1 条真该改的方向（把「站点上的证据数字」从字面串断言改成可复算溯源），不采纳整体重写。**

- 当前方案最贵的决定：把**别人项目的测试数字**以字面串写进 `REQUIRED_TEXT` 并只做子串存在性断言（`tools/check_site.py:38-41`：`"16/16"`、`"391 passed"`、`"10/12"`、`"0 个真实用户"`），而 `README.md:31` 宣称「证据数字（16/16、391 passed、10/12）可由 `tools/check_site.py` 在本树复算」。实测：`grep -rn "391 passed\|16/16\|10/12" -r .` 的命中只在 `site/index.html:140,202,291,297,318,324,336`、`PAPER.md:55`、`README.md:31`、`PREREG.md:50`、`tools/check_site.py:38-40`（命令输出）——**本树内没有任何可复算这些数字的证据文件**（`site/evidence/` 只有 `llm-lab-report.html` 与 `llm-lab-result.json`）。代价：站点对外宣称的可信度锚在一个不会随证据漂移而变红的字符串上；证据项目一旦改动，站点静默过期。这正好是 3.1–3.3 那类「门看起来绿但没约束住」的同源问题。
- 如果今天重做：每个证据数字在 `site/evidence/<slug>.json` 落一份机器可读记录（含 `metric`、`value`、`source_repo`、`source_commit`、`measured_at`），`tools/check_site.py` 从 JSON 读值并断言与 `index.html` 文案一致（`llm-lab-result.json` 已是这个形状，`tools/check_site.py:203-220` 已经在验 `steps`/`all_passed`/`total_cost_usd`/`verdicts`，只是没推广到 `16/16`、`391 passed`、`10/12`）。这不是改研究结论，只把「字符串在场」升级为「字符串 = 证据」。
- 迁移成本与回滚点：影响面 `560 total` 行 Python（`wc -l` 输出）+ 3 个新 evidence JSON + `site/index.html` 文案不动；工作树干净（`git status --porcelain` 无输出），回滚为单 commit `git revert`（底物 HEAD `3dbc44c8fd8615f1f32b3ca14dac5c2102b4fb58`，`git rev-parse HEAD` 输出）。人力与墙钟**未测量**，不写估算。
- 真该改 vs 只是更优雅：真该改 = 上述证据溯源 + 3.1–3.6 的六个门洞；只更优雅 = 把 `eval/cases.jsonl` 的 20 条 `verify` 抽公共 bootstrap（省行数但改题面语义）、把 `check_site.py` 拆成多模块（`249` 行单文件对零依赖静态站足够），均不采纳。
- 与第 1/2 条交叉：方案层的溯源改动只增加一次 JSON 读，不影响第 1 条「100 倍做不到」的结论（`check_site wall=0.05 s`，命令输出）；第 2 条「删一半」仍不成立，因为 `tools/check_site.py:19-60` 的契约常量与 `eval/cases.jsonl` 的 20 条题都是功能本体。

## 5. 以顶级工程师的标准，把这个项目重新打磨一遍（题面 `.agent-memory/prompts/five-questions.md:45`）

**裁决：采纳（列出 6 项有判据的差距；本轮只审不改，改动列待办）。**

| # | 现状证据 | 差距 | 改法 | 验证方式 |
|---|---|---|---|---|
| 5.1 | `README.md:31` 写「证据数字（16/16、391 passed、10/12）可由 `tools/check_site.py` 在本树复算」；实际 `tools/check_site.py:38-41` 只做 `item not in parser.text` 子串断言（`:146-148`）；`grep -rn "391 passed\|16/16\|10/12"` 在本树无任何证据文件命中（命令输出） | 文档承诺的「可复算」与实现不符，站点数字过期不会变红 | 落 `site/evidence/<slug>.json` 并让检查器断言「文案 == 证据值」；或把 README 口径改成「本树只校验文案在场，数字溯源见 PAPER.md」 | 篡改 `site/index.html:202` 的 `391 passed` → `392 passed` 必须 `rc=1`（现在不会） |
| 5.2 | `tools/check_site.py:110-115` 对 http(s)/协议相对 URL 直接 return，`:243` 仍打印 `PASS ... zero CDN`；复现 `C) CDN img rc = 0`（命令输出） | 站点核心卖点「零 JS 零 CDN」只对 CSS 生效，图片/外链不受约束 | 对 `img`/`source`/`link`/`a[href]` 的外链统一 `fail`（`a` 可白名单） | 3.1 复现脚本必须 `rc=1` |
| 5.3 | `tools/check_site.py:57` 的 `[A-Za-z]:\\\\` 只匹配双反斜杠；复现 `A) winpath single-backslash: 'C:\\Users\\me\\x' -> False`（命令输出） | 泄漏检测漏掉真实 Windows 路径 | 改单反斜杠 + 加一条自测用例 | 含 `C:\Users\me` 的公开文件必须 `rc=1` |
| 5.4 | `eval/run_cases.py:154-155` selftest 变红返回 `0`、全绿返回 `3`；文件头 `:14` 只声明 0/1/2；本轮 `--selftest` → `19/20` 且 `ST_EXIT=0`（命令输出） | 退出码契约与文档不一致，`--selftest` 的「成功」是 exit 0，容易被 CI 当成「题库全绿」 | 文件头补 3 的语义，或改为变红返回 1、全绿返回 2 | `python3 eval/run_cases.py --selftest; echo $?` 的含义在文档与实现里一致 |
| 5.5 | `tests/test_repo_hygiene.py:21` `MAX_FILES = 3000`，`:27-28` 到限直接 `return`（静默截断）；`test_something_was_scanned`（`:36-38`）只断言「扫到 ≥1 个 .py」 | 仓库长大后卫生测试静默只查前 3000 个文件，仍报绿（假绿） | 到限时 `assert` 失败或打印 WARN 并计入失败 | 造 3001 个 `.json`（临时目录）必须让 `test_json_parses` 失败或显式 WARN |
| 5.6 | `tests/test_check_site.py:24-30` `subprocess.run([sys.executable, str(CHECKER)], cwd=str(ROOT), capture_output=True, text=True)` 无 `timeout=` | 检查器挂死会挂死 CI，无上限 | 加 `timeout=60` | 人为让 `check_site.py` `sleep`（临时副本）时测试必须失败而非挂住 |

- `tests/test_check_site.py:53-81` 的 fail-closed 测试只 patch `check_site.SITE`（`:76`），而 `INDEX`/`CSS` 是模块常量（`tools/check_site.py:16-17`），所以该测试只走「必需文件缺失」分支（`tools/check_site.py:130-136`）变红，**HTML/CSS 契约分支从未被证明会红**。本轮探针必须同时 patch `SITE`+`INDEX`+`CSS` 才能命中真实分支（`/tmp/pf_probe4.py` 做法）。改法：测试里用 `monkeypatch` 同时替换三个常量，或让 `main()` 从 `SITE` 派生 `INDEX`/`CSS`。
- 不属于本轮的差距：CI `.github/workflows/pr-checks.yml:19` 用 `python-version: "3.11"`，本机 `Python 3.12.3` / `pytest 7.4.4`（命令输出）；仓库无 `requirements.txt`（`ls` 输出），`pr-checks.yml:29-33` 的安装步骤因此走 `if [ -f requirements.txt ]` 的空分支，属环境差异，本轮不改。远端 CI 实跑结果本轮未验证（无网络核验）。

---

## 待办 / 未做

- **未做（本轮只审不改）**：3.1 外链绕过 zero CDN、3.2 Windows 路径漏检、3.3 `data-label` 注释可满足、3.4 非 UTF-8 裸异常、3.5 `doc` 空正则恒真、3.6 非法正则裸 `re.error`；5.1–5.6 的文档/测试/退出码修补；第 4 条的 `site/evidence/<slug>.json` 证据溯源。建议顺序：先 5.2 + 3.1（站点核心卖点的门洞）→ 3.5/3.6（题库门会红）→ 3.2/3.3/3.4 → 5.1 溯源 → 5.4/5.5/5.6。
- **做不到**：`100 倍` 性能目标（`pytest wall=4.98 s` → 100 倍约 `0.05 s`，`check_site wall=0.05 s` → 100 倍约 `0.5 ms`，均低于解释器启动；实测提升 `0 倍`，来源为 `git status` 无变更与三条 `time` 命令输出）；「找出所有边界」的穷尽性证明（六类已枚举，6 条可复现漏洞见上）；真实浏览器渲染/可访问性验收（本轮无 GUI 通道）；cProfile 热点定位（`resource-guard --check` `EXIT=2` + 磁盘 `crit` + 10 分钟时间纪律，故写「未测量」）。
- **没做**：不改源码/数据/配置、不 commit、不 push（`git -C portfolio-site status --porcelain` 无输出；`AGENTS.md` 第 3 条）。探针只写 `/tmp`，项目文件零写入；未发现源码被外部改动。
- **一句话总结**：先补 5.2/3.1——让 `tools/check_site.py` 对外链图片真的变红，因为站点最核心的卖点「零 JS 零 CDN」目前只约束 CSS，图片换成 CDN 链接检查器仍打印 `PASS ... zero CDN`（`tools/check_site.py:110-115` + `:243`，复现 `C) CDN img rc = 0`）。
