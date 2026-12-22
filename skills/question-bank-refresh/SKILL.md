---
name: question-bank-refresh
description: 每日增量刷新 web-interview 题库的标准作业流程（SOP）：从数据源镜像、真题差集分析、deep-research 采集、按 interview-question-architect 规范出题、question-lint 与 build 门禁、gh-pages 部署、README 考题索引与数据源基线同步。当需要"更新题库/补充真题/对齐 zencareer 面经/巡检题库过期断言"时使用本技能，不要凭记忆写版本号或出题。
---

# 题库增量刷新技能（Question Bank Refresh SOP）

本技能是 `web-interview` 题库的**日常增量维护作业标准**。它把「采集 → 差集 → 出题 → 门禁 → 部署 → 回写索引」固化成可重复执行的流水线，并把每一步的**已知坑**写在明面上，避免下一轮重踩。

执行本技能前先读：
- `skills/interview-question-architect/SKILL.md` —— **出题与答案架构的权威规范**（本技能只管流程，规范以它为准）
- `contributors/authoritative-sources.md` —— **数据源 SSOT + 版本基线快照**（所有版本断言以此为准）
- `docs/06.03.ai/README.md` —— 学科导读与考题索引（新增题必须回写）

---

## 0. 铁律（违反即返工）

1. **不凭记忆写版本号。** 任何「X 框架第几版 / Y 提案第几阶段 / Z 规范是否定稿」的断言，必须回 `repos/` 本地镜像或官方原文核对后再写。真实教训：MCP 协议版本曾长期写 `2024-11-05`，而 2026-07-28 已是**无状态大版本**（移除 `initialize` 握手、Roots/Sampling/Logging 废弃、`tasks` 降级为扩展、服务端发起请求改为 MRTR）——照抄旧写法等于教错。
2. **真题必须有出处。** 每道新题要能定位到：牛客面经帖 URL，或 `repos/<仓>/<相对路径>:<行号>`。L3 聚合站只能当线索，不能当事实源。
3. **`<Answer>` 内禁止任何 Markdown 标题。** 区块用 `**核心结论:**` / `**原理解析:**` / `**规范实现:**` / `**面试官视角:**` / `**延伸阅读:**`。
4. **锚点唯一且规范。** `{#p0~p5-全小写字母数字连字符}`，全库不得重复。
5. **新增题必须回写索引。** `docs/06.03.ai/README.md` 的「核心主题与考题索引」与全景图，否则索引与正文脱节。
6. **不泄露凭据。** `GH_TOKEN` / `gh auth` 只从环境变量与 keychain 取；仓库内、Skill 内、报告内一律不写 token、cookie、私钥。提交前必须扫一遍。
7. **不删历史。** 远端分支一律保留；禁止 `git branch -D` / `git push --delete` / `--force`（`gh-pages` 由部署脚本按既有契约推送，不额外操作）。

---

## 1. 环境准备

```bash
export PATH="/usr/local/bin:$PATH"   # node / npm / pnpm / gh 都在 /usr/local/bin
cd /Users/chengle/code/github/web-interview
```

**工作区约定**：源码分支是 `main`，构建产物分支是 `gh-pages`。**在 `main` 上工作**，用隔离 worktree，不要在 `gh-pages` 上改源码。

需要**两个** worktree，因为 `scripts/deploy.sh` 硬性要求「当前分支是 `main`」，而同一个分支不能被两个 worktree 同时检出：

```bash
git fetch origin --prune

# A) 长期保留的 main 工作区（部署用）
git worktree add ../.worktrees/web-interview-main -b main origin/main   # 已存在则跳过

# B) 当天的一次性工作区（改题库用，分支名带日期避免撞车）
git worktree add ../.worktrees/qb-refresh-$(date +%Y%m%d) -b feature/question-bank-refresh-$(date +%Y%m%d) origin/main
cd ../.worktrees/qb-refresh-$(date +%Y%m%d) && pnpm install
```

> ⚠️ `main` 上**没有** `pnpm-lock.yaml`，所以不能用 `--frozen-lockfile`。用 `pnpm install`（corepack 固定 `pnpm@9.15.4`）即可；装出来的 `pnpm-lock.yaml` 不要提交。
>
> ⚠️ 部署工作区也要 `pnpm install`——`deploy.sh` 会在那里跑 `npm run build`，没有 `node_modules` 直接失败。

---

## 2. 刷新数据源镜像（`repos/`）

`repos/` 是本地数据源镜像，**已在 `.gitignore`，不入库**。刷新脚本：

```bash
bash skills/question-bank-refresh/scripts/refresh-sources.sh
```

镜像分两类：

| 类别 | 用途 | 克隆方式 |
| :--- | :--- | :--- |
| **L2 真题仓** | 挖真题题面（带热度/出题公司标注的 pro-collection 系列价值最高） | `--depth 1` |
| **L0 官方仓** | 核对版本断言、规范原文、CHANGELOG | `--depth 1 --filter=blob:none` |

> **坑 1**：`--filter=blob:none` 的仓读文件时会触发按需下载，**必须联网**；离线环境会读失败。此时改用 `web_fetch` 取官方原文。
> **坑 2**：目录名是**扁平化**的 `repos/<basename>`，没有 `tc39/`、`vuejs/` 这类组织层级，且不同仓可能撞名（如 `awesome-interview-questions` 与 `MaxAbramchuck/awesome-interview-questions` 同名）。克隆前先看目录是否已存在。
> **坑 3**：部分仓**已停更**（`vuejs/rfcs` 停在 2023-10、`vuejs/core-vapor` 声明不再维护、`proposal-signals` 停在 2025-08）。**停更仓不能作为一手依据**，只能作背景参考。

---

## 3. 真题差集分析（决定「补什么」）

### 3.1 三条数据流

```
[1] zencareer 面经快照  careers/resume/2026/jobs/agents/mianjing.json   （E 层，本机一手）
[2] 牛客面经帖          nowcoder.com 只读抓取                            （L2，一线真题）
[3] 本地题库仓          repos/interview-question/ 等                     （L2，滞后但带热度）
                          |
                          v
              [4] 与 docs/ 现有题目标题做差集
                          |
                          v
              [5] 布鲁姆过滤 + 岗位画像加权  ->  候选新题清单
```

### 3.2 差集脚本

```bash
python3 skills/question-bank-refresh/scripts/gap-audit.py
```

它会输出：**面经题对题库的覆盖打分**（低分 = 高概率未覆盖）与**主题级空白清单**。

> **坑 4（最容易犯）**：做覆盖判定时**必须只扫「题目标题 + slug」**。若扫全文，`import ... from '!!raw-loader!...'` 引入的代码正文、`memory`/`stream`/`rag` 这类词会把覆盖率算成 100%，得到「全覆盖」的假结论。第一轮就是因为扫全文而误判为「零缺口」。
> **坑 5**：行为题与 HR 题（"为什么没留用""怎么学习新技术"）天然低分，**不是缺口**——本库定位是技术面试题库，行为题另见 `docs/99.interview/`。

### 3.3 牛客只读抓取要点

牛客帖子是 SSR 渲染，**正文在 HTML 内联 JSON 里**，不在 `<article>` 标签中：

- 字段优先级：`content` > `desc`（`desc` 常是截断预览）
- 正则：`"desc":"((?:[^"\\]|\\.)*)"` / `"content":"..."`，取值后 `json.loads('"'+raw+'"')` 反转义
- 部分帖子 `data-server-rendered="true"` 且正文直接落在 `nc-slate-editor-content` 里，可用 HTML 兜底
- 抓取要**逐个 URL 抓、逐个落盘**，不要一次打包；单页 HTML 可达 50KB+，直接读会冲掉上下文

```bash
python3 skills/question-bank-refresh/scripts/fetch-nowcoder.py <url> [<url>...]
```

> **坑 6**：牛客有频控，连抓会返回不含正文的骨架页。**看到 `TITLE: 牛客网 - 找工作神器` 就是没抓到正文**，换 URL 或隔开重试。
> **坑 7**：`web_fetch` 抓牛客会被截断（50KB 中段被丢），而正文常在中段。**抓牛客一律用脚本落盘后定向 grep，不要用 web_fetch 整页读。**

---

## 4. 采集（deep-research）

按 `/deep-research` 的 D-S-C-C-S 流程执行，**三路并行**：

| 路 | 目标 | 产出 |
| :--- | :--- | :--- |
| **A. 一线真题** | 牛客 + zencareer 面经快照 | 候选题面 + 出处 + 出现次数 |
| **B. 本地语料** | `repos/` 里的题库仓 | 候选题面 + 仓内路径行号 + 热度/出题公司 |
| **C. L0 核验** | 官方规范/CHANGELOG/官网 | 版本基线 + 证据路径 + 反证检查 |

**C 路（版本核验）的必查清单**（每条都要给「直接断言 / 官方声称 / 未核实」三档措辞）：

- MCP：当前协议版本、该版本相对上一版的破坏性变更、哪些能力已 Deprecated
- 构建工具：Vite / Rolldown / Rspack / Biome 的当前主版本与迁移要点
- 框架：React / Vue 的当前版本与最近两个小版本的新特性
- TC39：finished 表的「Expected Publication Year」↔ ES 版本映射；**特别核 Stage 3/2.7 的「看起来快定稿实际被退回」项**
- 浏览器特性：分列「规范定稿 / 首个实现版本 / Baseline 状态与日期」
- 底座：WebGPU 规范状态（W3C CR Draft ≠ Recommendation）、Wasm 规范版本、WasmGC 是否已进核心规范

> **坑 8**：`reactjs/rfcs` 仓 `pushed_at` 停在 2024-06，**已合入 RFC 文本只到 0227**；`use` 的 RFC 至今仍是 open PR。**不能**写"`use` 出自 reactjs/rfcs RFC #xxx"。
> **坑 9**：厂商性能与兼容性宣称（「10-30x faster」「full plugin compatibility」）是**利益相关方陈述**，写成「官方声称」，不写成事实；官方自己的兼容性矩阵里若存在 "Partially compatible" 条目，要一并说明。
> **坑 10**：**克隆的官方仓也可能停更**。`vuejs/core-vapor` 的 README 指向的 `vapor` 分支已不存在——**先读仓的 README 再信它的指向**。

---

## 5. 出题与回写

1. 每道新题先过 `skills/interview-question-architect/SKILL.md` 的**五维质量评估**（有效性/信度/区分度/时间合理性/贴近实际），五维都 ≥6 才收录；
2. 题目必须是**面试官口吻**、**单一考点**、含疑问代词或真实情境；
3. 答案按**答案金字塔**写：`核心结论` → `原理解析` → `规范实现` → `面试官视角`（含追问链）→ `延伸阅读`；
4. MDX v3 兼容：正文不得出现未转义的 `<数字`（写「小于 100ms」或用反引号），反引号内不得有裸 `${...}`；
5. **回写 `docs/06.03.ai/README.md`**：全景图节点 + 「核心主题与考题索引」条目；
6. 涉及版本断言的题目，**同步更新 `contributors/authoritative-sources.md` 的「版本基线快照」表**。

---

## 6. 门禁（必须全绿才允许提交）

```bash
cd /Users/chengle/code/github/.worktrees/web-interview-refview 2>/dev/null || cd <worktree>
node scripts/question-lint.js          # 锚点格式/重复 slug；WARN 也要清零
python3 skills/question-bank-refresh/scripts/spec-audit.py   # TOC 纯净度 / MDX 转义 / 答案金字塔
npm run typecheck
npm run build                         # Docusaurus 构建 0 错误
```

再自查：
- 新增/修改的 `docs/**/*.md` 里 `<Answer>` 外无游离的 Markdown 标题；
- 全文搜索未转义的 `<` + 数字；
- 锚点全库唯一：`grep -rho '{#[pP][0-5]-[^}]*}' docs/ | sort | uniq -d` 的结果里，**README 索引复述属正常**（仓库既有结构），真正要关注的是**同一文件内**重复。

> **坑 13（构建报 ENOENT 但内容没问题）**：`build/` 目录残留时，Docusaurus 可能显示「Server: Compiled successfully」后抛
> `ENOENT: ... open 'build/__server/server.bundle.js'`——**这不是 MDX 错误**，是产物目录脏了。清干净再构建：
> ```bash
> npm run clear
> rm -rf "$PWD/build" "$PWD/.docusaurus"     # 必须用绝对路径
> npm run build
> ```
> 相对路径的 `rm -rf build` 在某些受管 shell 下会被安全策略拦下，导致脏目录没清掉、构建继续失败。
>
> **坑 14（自检脚本的判定口径）**：`spec-audit.py` 判 ERROR 的只有三类——`<Answer>` 内出现 Markdown 标题、正文出现 `<` **紧跟**数字（`< 100ms` 带空格是安全的）、**纯正文**出现 `${...}`（围栏代码与行内反引号里都是字面量，安全）。答案金字塔与字数偏差只报 WARN，因为旧文档大量使用「核心概念 / 机制说明」等变体。
>
> **坑 15（镜像刷新会被网络拖死）**：`git clone` / `git fetch` 在网络拥塞时可能**长时间挂住**（实测一次 `biome` 的 fetch 挂了几分钟），整轮刷新就此卡住。脚本已内置三道保护：`GIT_TERMINAL_PROMPT=0`（禁止交互式凭据提示）、`http.lowSpeedLimit=1000 / lowSpeedTime=30`（传输过慢主动中断）、以及单仓墙钟看门狗 `CLONE_TIMEOUT`（默认 300 秒，超时放弃该仓并继续下一个）。**不要为了让脚本「跑完」而删掉这些保护**——单仓失败是可接受的，整轮卡死不可接受。
>
> **坑 16（串行刷 22 个大仓会把整轮墙钟吃光）**：看门狗只保证「不挂死」，不保证「跑得完」。22 个 L0 大仓（`rolldown` / `rspack` / `universe` / `specification` …）串行更新，每个最长 90s，一轮就是 30 分钟以上——实测直接吃满 3000s 超时，**一个新仓都没补上**。
> 正确做法（已落地在 `refresh-sources.sh`）：
> - **克隆优先于更新**：新仓带来新考点，旧仓更新只是保鲜，先保证覆盖面；
> - **分批并行**：默认 4 并发（macOS 自带 bash 3.2 没有 `wait -n`，用「分批 `wait`」实现）；
> - **`SKIP_UPDATE=1`**：只补齐不更新，网络拥塞时用。
> 实测 34 个仓（12 真题仓 + 22 L0 官方仓）**4 分钟内补齐**，其中 `openai-agents-python` / `whatwg-html` / `vercel-ai` 三个仓 HEAD 为当日。
>
> **坑 17（镜像放按日期新建的工作区里，每晚会重克隆 1.2GB）**：每日任务的工作区是 `qb-refresh-<日期>`，镜像若跟着工作区走，每晚都要把 34 个仓重新克隆一遍、结束时再删一遍 1.2GB。
> 正确做法：**镜像放持久共享目录，工作区里用符号链接指过去**。
> ```bash
> SHARED=/Users/chengle/code/github/.cache/web-interview-repos
> mkdir -p "$(dirname "$SHARED")"
> [ -d "$SHARED" ] || mv "$WT/repos" "$SHARED"     # 已有镜像直接搬过去
> cd "$WT" && ln -sfn "$SHARED" repos
> REPOS_DIR="$SHARED" bash skills/question-bank-refresh/scripts/refresh-sources.sh
> ```
> 两个配套细节：
> - `.gitignore` 里要写 `repos`（**不带尾斜杠**）——目录模式 `repos/` 不匹配符号链接，会让它变成未跟踪文件；
> - 脚本里统计仓数要用 `ls -1 "$REPOS"` 而不是 `find ... -type d`——`find` 默认不跟随符号链接，会数成 0。
>
> **坑 18（在别的 worktree 里 `git checkout -B main` 会悄悄弄坏 main 工作区）**：分支引用 `refs/heads/main` 是**所有 worktree 共享**的。在 A 工作区执行 `git checkout -B main origin/main`，git 会把 `main` 引用推到新提交，但**不会更新已经检出 main 的 B 工作区的索引与文件**——B 工作区的 `git status` 于是显示一堆「已暂存的修改」（内容其实是旧版本），而 `git pull` 却说「Already up to date」。
> 后果很阴险：部署工作区一旦带脏状态，`scripts/deploy.sh` 会直接拒绝执行（要求工作区干净），而看起来又「已经是最新的」。
> 正确做法：**要更新 main 工作区就进到它里面操作**——
> ```bash
> git -C /Users/chengle/code/github/.worktrees/web-interview-main fetch origin --prune
> git -C /Users/chengle/code/github/.worktrees/web-interview-main pull --ff-only origin main
> ```
> 其它工作区一律用**带日期的独立分支名**（`feature/question-bank-refresh-<日期>`），永远不要在它们里面动 `main`。
> 万一已经弄脏，`git restore --source=HEAD --staged --worktree -- .`（**不要**用 `git reset --hard`）即可复原，内容不会丢——因为改动早已在提交里。
>
> **坑 19（镜像刷新的 update 阶段会跑超 1 小时，必须与采集并行）**：坑 15/16 只覆盖了「单仓不挂死」和「补齐不超时」，但**「补齐 + 全量更新」合起来仍然会超时**。2026-10-20 实测：34 个仓全部已存在（clone 阶段瞬间完成），光 update 阶段就**跑满 60 分钟仍未结束**（理论上限 34 ÷ 4 × 120s ≈ 17 分钟，实际远超——大仓 `git fetch --depth 1` 的看门狗是软约束）。
> 正确做法：
> - **采集与镜像刷新并行**：update 阶段丢后台跑，主流程直接用**已有镜像**做采集与 L0 核验，不要串行等它；
> - 镜像已齐时用 `SKIP_UPDATE=1`（只补齐不更新）——多数轮次不需要保鲜；
> - 需要更新时**分两次跑**：`bash refresh-sources.sh l0` 与 `bash refresh-sources.sh l2`；
> - 提高 `CONCURRENCY`（默认 4，可设 8）换取更短墙钟。
> **镜像是否健康，用「各仓最后提交时间」判断，不要用「脚本是否跑完」判断**——脚本被超时杀掉时，镜像里已更新的那部分仓依然是新的（2026-10-20 实测：超时后 34 仓齐全，biome / rolldown / rspack / vite / vercel-ai / openai-agents-python 等关键 L0 仓均为当日或前日，`specification` 为 2026-10-17，足够支撑版本断言）。
>
> **坑 20（`gap-audit.py` 的主题探针有假阳性，报空白后必须手工 grep 复核）**：探针是**固定的正则短语匹配**，语序一变就漏判。实测：探针把「同域并发连接数」判为空白，但 `docs/08.network/04.http/01-http-basics.md:566` 实际已写「同域最多 6 个并行连接」——探针正则 `同域.*并发` 匹配不到「同域最多 6 个并行连接」这种语序。
> **处置：探针报出的每个空白项，录题前都要手工 `grep` 一遍正文确认**。否则会对已覆盖的主题重复出题，破坏「同文件内锚点唯一」并稀释题库。
>
> **坑 21（`mianjing.json` 的 `company` 字段不是信源层级，要读 `source_url`）**：`company` 标着「题库」的条目，`source_url` 实际分两类——
> - **L2 可用**：`github.com/youngyangyang04/llm-master/...`、`raw.githubusercontent.com/zgd716/AgentGuide/...`、`zchary1106.github.io/agent-interview-hub/...`（GitHub 原始仓 / Pages）；
> - **L3 只能用做线索**：`developer.aliyun.com/article/...`、`developer.cloud.tencent.cn/article/...`、`gitcode.csdn.net/...`（大厂开发者社区转载）。
> 2026-10-20 实测：「Harness Hill-Climbing」只出自 aliyun（L3）且**在 34 个镜像仓里 0 命中**，无 L0/L1/L2 佐证 → **不录**；而「BLEU/ROUGE 的局限」「过程指标」出自 GitHub 原始仓（L2）→ **可录**。
> **判断信源层级要读 `source_url`，不能读 `company`**。L3 来源的题面不得直接录成真题，除非另找 L0/L1/L2 出处。
>
> **坑 22（论文级断言也要回原文核对，别凭记忆写年份）**：「某方法是哪一年提出的」和「框架第几版」是同一类风险。实测：容易写成「PRM 是 2024 年的新方法」，而原文是 Lightman 等 **2023-05-31** 的 arXiv:2305.20050《Let's Verify Step by Step》，开源 PRM800K（80 万条步骤级标注），且其结论**限于数学推理任务**（MATH），不可外推为「所有业务 Agent 都该上 PRM」。
> 核对入口：arXiv `https://arxiv.org/abs/<id>`（abs 页含 authors / submitted 日期 / 摘要 / BibTeX）、ACL Anthology `https://aclanthology.org/<id>/`（含 venue / 页码 / 作者）。
>
> **坑 23（`web_search` 挂掉时，`web_fetch` + `curl` 照样能核原文，且更省上下文）**：`web_search` 偶发返回 `MATRIX_TOOL_REQUEST_FAILED`。此时直接取官方页面即可：
> - `web_fetch "https://arxiv.org/abs/2305.20050"` —— 拿到 authors、submitted 日期、摘要；
> - `curl -sL <url> | grep -iE "citation_author|citation_date|<title>" | sed 's/<[^>]*>//g'` —— 比整页 `web_fetch` 省得多，ACL Anthology 走这个套路能一次核到 venue / 页码 / 作者。
> 注意 `web_fetch` 会把整页塞进上下文，**大页面一律用 `curl` + `grep` 定向取字段**。
>
> **坑 24（MCP 规范站有两套 URL 前缀，别拼错）**：
> - 规范正文树：`https://modelcontextprotocol.io/specification/2026-07-28/...`（如 `changelog`、`basic/index`）；
> - 文档树（client-best-practices、architecture 等在 `docs/docs/<version>/develop/clients/`）：`https://modelcontextprotocol.io/docs/2026-07-28/develop/clients/client-best-practices`。
> 把文档树拼成 `/specification/<version>/develop/...` 会 **404**（实测）。从镜像仓找路径时对应关系是 `repos/specification/docs/docs/<version>/develop/clients/*.mdx` → 站点 `/docs/<version>/develop/clients/*`。用 `curl -sL -o /dev/null -w "%{http_code}"` 逐个探活再写进「延伸阅读」。

---

## 7. 提交与部署

```bash
git add -A && git diff --cached | grep -nE "gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY" && echo "WARN: 疑似凭据" 
```
命中即**停止提交**，先清理。

```bash
git commit -m "feat(docs): 补充 <主题> 面试题并同步索引（<日期>）"
git push origin feature/question-bank-refresh
```

部署由 `scripts/deploy.sh` 完成，它要求：
- 当前分支是 `main`、工作区干净；
- 存在名为 `web` 的远端（`git remote add web git@github.com:zenHeart/web-interview.git`）与 `origin` 远端；
- 脚本自身会 `npm run build` 并把产物推到 `gh-pages`，并写入 `deployment-meta.json` 记录源 commit。

> **坑 11**：`web` 远端默认**不存在**，部署前要先 `git remote add web <url>`。
> **坑 12**：部署脚本要求**在 `main` 分支上**且工作区干净，所以流程是：功能分支改完 → 合到 `main` → 在 `main` 上跑部署。
> **坑 25（部署后立刻 curl 可能拿到 CDN 旧页，误判成"部署失败"）**：`blog.zenheart.site` 前面挂了 CDN，响应头带 `cache-control: max-age=600` 与 `x-cache: HIT`。2026-10-20 实测：`deploy.sh` 推送成功（`gh-pages` 已前进、`deployment-meta.json` 的 `sourceCommit` 正确），但紧接着 curl 两个内容页，新锚点**全部 grep 到 0 个**；再过一两分钟重查，全部命中。
> **处置：线上校验失败时，先看 `last-modified` 与 `x-cache` 头再下结论**——
> ```bash
> curl -sI "https://blog.zenheart.site/web-interview/docs/ai/protocols-ecosystem/" | grep -iE "last-modified|x-cache|age"
> ```
> `last-modified` 早于本次部署的构建时间 = 拿到的是旧缓存，**等 1~2 分钟或加 cache-busting 查询串重查**；`last-modified` 已更新却仍无锚点，才是真失败。
> **另外别只校验内容页**：本次实测中 README 学科索引页**先**更新（命中 1），内容页**后**更新（先 0 后 1）——两者不同步是常态，**五个锚点都要逐个查，且以内容页为准**。
>
> **坑 26（`skills/` 下的改动也要走完整部署回路）**：本技能的坑列表、`references/sources.md` 不在站点构建范围内，但**改了它们就要重新走「提交 → PR → squash 合 main → 在 main 工作区 deploy」**，否则 `deployment-meta.json` 记录的 `sourceCommit` 会落后于 `main` HEAD，可追溯性断链。代价是一次约 3 分钟的 build，值得。
>
> **坑 27（牛客正文抽取失败与 host 无关，判据是 `content` 字段在不在）**：2026-10-21 实测，同一帖子用 `api-cdn.nowcoder.com` 与 `www.nowcoder.com` 抓，**返回的是同一后端的同一结果**——两者的字节数与 `content` 字段数完全一致。所以**不存在「换个 host 就能绕过」这回事**，别在这上面浪费时间。真正的失败形态有两种：
> - `TITLE: 牛客网 - 找工作神器` = 整页骨架（原坑 6）；
> - **标题正常但 `(未抽取到正文)`** = 页面拿到了、SSR 内联 JSON 的 `desc`/`content`/`richText` 没抽到（本次实测同一 URL 首次失败、约 1 分钟后重试即恢复）。
>
> 处置：**判据是抓下来的 HTML 里有没有 `"content":"` 字段**，不是 URL host；失败就隔开重试（同 URL 重试即可，无需换源）。另注意 `fetch-nowcoder.py` 的 `extract_blocks` 只收长度 > 40 的块，**正文极短的帖子会被判成「未抽取到正文」**，此时先看原始 HTML 再下结论。
>
> **坑 28（牛客「汇总帖」是有效 L2 出处，但正文可能被作者自己截断）**：`discuss/860538803759386624`（AI-Agent 面试题汇总）这类汇总帖的 `content` 字段长度是**作者粘贴时的上限**（实测恰好 11500 字符，且结尾停在代码块中间）。**抓到的正文「戛然而止」不一定是抓取失败，可能是原帖就这样**——重试无用，别把时间花在「补全正文」上。汇总帖里成组的真实题面（如位置编码、复读机、vLLM、A2A）依然是可用的一线出处。
>
> **坑 29（`question-lint.js` 的重复锚点检测是「按文件」的，不是全库）**：`scripts/question-lint.js` 里 `const seen = new Map()` 在 `lintFile()` **内部**创建，因此它只拦**同一文件内**的重复锚点；跨文件的重复锚点不会报错——这正是各学科 README 索引可以复述锚点的原因（实测全库有 96 种锚点跨文件重复）。
> 后果：**question-lint 全绿 ≠ 锚点全库唯一**。新增题目后仍要自己确认全局唯一：
> ```bash
> grep -rho '{#[pP][0-5]-[^}]*}' docs/ | tr 'A-Z' 'a-z' | sort | uniq -d
> ```
> 命中项里绝大多数是「README 索引复述 + 正文定义」这一对，属仓库既有结构；**只需确认新加的锚点没有第三处出现**。
>
> **坑 30（`gap-audit.py` 的主题探针报空白后，仍要分「假阳性」与「真空白」两类处置）**：2026-10-21 实测两个报空白的项，处置方式完全不同：
> - 「同域并发连接数」= **假阳性**（坑 20 再确认）——`docs/08.network/04.http/01-http-basics.md` 已写「同域最多 6 个并行连接」，探针正则匹配不到这种语序；
> - 「延时消息 / 内存态持久化」= **真空白**（正文里只有 webpack 延迟队列的代码示例，语义无关），但**本轮仍不录**——不是不能录，而是**没有 L2 一线出处**（2026 面经池里无信号）。
>
> 处置准则：**真空白 + 有 L2 出处 → 录；真空白 + 无 L2 出处 → 记进缺口清单，不硬凑**。宁可留缺口，也不要为填空白而自拟题面。
>
> **坑 31（数学结论要在自己的实现上跑一遍才算核过）**：像「RoPE 的注意力内积只依赖相对距离」这类结论，光看论文不够。2026-10-21 用 TypeScript 复刻 `ropeRotate` 并数值验证：整体平移后内积差 **1.22e-8**（float32 精度内），而改变相对距离内积变化 **9.04e-1**——结论与实现同时成立。**面试官追问「怎么证明」时，能当场跑出这两组数字比背公式强得多。**
> 核对时注意主流实现的两个细节：**半拆分布局**（`x[:d/2]` 与 `x[d/2:]`）与 **频率公式 `invFreq = base^(-2d/dim)`**，两者共同决定数值，别写错成交错配对。
>
> **坑 33（用 heredoc / 脚本批量写中文，可能悄悄写入 U+FFFD 替换字符，且仓库里已有存量）**：`cat >> file <<'EOF'` 与 `python3` 写文件在处理中文时**偶发把某个汉字写成 `U+FFFD`（码点 U+FFFD）**，且**文件能正常渲染、构建全绿、lint 全绿**——只有肉眼读那一句才会发现。2026-10-22 实测：`docs/06.03.ai/05.runtime-internals.md` 的「重试一个必然失败的请求」里的「的」在 **origin/main 里就已经是 `U+FFFD`**（2 个替换字符），已在线上站点存在多日，本轮顺带修掉。
> 处置：**每次批量写完中文正文，必须全库扫一次替换字符**（这是最便宜的"内容体检"）：
> ```bash
> python3 - <<'PY'
> from pathlib import Path
> bad = 0
> for p in list(Path('docs').rglob('*.md')) + list(Path('contributors').rglob('*.md')) + list(Path('skills').rglob('*.md')):
>     n = p.read_text(encoding='utf-8', errors='replace').count('\ufffd')
>     if n:
>         print(f"CORRUPT {p}: {n}")
>         bad += n
> print("total:", bad)
> PY
> ```
> 输出 `total: 0` 才算通过。**注意这个检查要覆盖 `origin/main` 已有的存量**——先跑一次全库扫描再动手改，能把"我新引入的"和"历史遗留的"分开归因。

> **2026-10-23 复现补充（重要）**：同一个坑在本轮**再次发生**，且暴露出一个更隐蔽的细节——**一个汉字会被替换成 _两个_ U+FFFD**（实测「清单」的「单」（U+5355）被写成 `U+FFFD U+FFFD`）。后果是：**「把 U+FFFD 删掉」并不等于修复**，删完会留下一个缺字的句子（「已开采清的唯一权威来源」），**而且 lint、spec-audit、构建全绿**——它们都不检查这个。正确处置：**按上下文把原字补回去**，不能只删。
> 写完中文正文的**固定动作**（每轮都要做，不能省）：
> ```bash
> python3 -c "
> from pathlib import Path
> bad=0
> for p in list(Path('docs').rglob('*.md'))+list(Path('contributors').rglob('*.md'))+list(Path('skills').rglob('*.md')):
>     t=p.read_text(encoding='utf-8',errors='replace')
>     for i,l in enumerate(t.split(chr(10)),1):
>         if chr(0xFFFD) in l: print(f'{p}:{i}: {l.strip()[:150]}'); bad+=1
> print('suspect lines:', bad)
> "
> ```
> 命中后**逐处人工读上下文补字**，不要批量替换。

> **坑 34（未开采牛客帖的最快发现路径：mianjing.json 的 `sources` 里藏着全部帖 id）**：`mianjing.json` 每条记录的 `sources` 数组**列出了该题被哪些帖子引用过**，把这些 URL 里的 nowcoder 帖 id 去重，得到的就是**该语料池涉及的全部牛客帖**（2026-10-22 实测 385 条记录共指向 **14 个 distinct 帖 id**）。与 `references/sources.md` 里已记录的高价值帖**取差集**，差集就是**尚未开采的真题帖**——本轮据此一次挖到 6 个未开采帖（字节 AI Agent 开发岗面经、网易 agent 测试一二面、字节 ai agent 评测实习生、Shopee AI 开发二面等），开出 6 道新题。
> 这个路径比 `gap-audit.py` 更直接：`gap-audit` 告诉你「哪些主题覆盖不足」，但**帖 id 差集告诉你「哪份原文还没读过」**——后者往往藏着成组的真题题面。
> ```bash
> python3 - <<'PY'
> import json, os, re, collections
> d = json.load(open(os.path.expanduser("~/code/github/careers/resume/2026/jobs/agents/mianjing.json"), encoding="utf-8"))
> ids = collections.Counter()
> for x in d:
>     for s in x["sources"] + [x["source_url"]]:
>         m = re.search(r"nowcoder\.com/(?:feed/main/detail|discuss)/([A-Za-z0-9]+)", s)
>         if m: ids[m.group(1)] += 1
> print(len(ids), "distinct nowcoder posts")
> for pid, n in ids.most_common(): print(pid, n)
> PY
> ```

> **坑 35（覆盖度打分必须用 CJK bigram，按空白切词会把中文题全部低估）**：做差集时若用 `re.split(r'\W+', q)` 切词，中文整句会变成**一个 token**（因为 `\w` 在 Python 里匹配 CJK），于是「上下文压缩」这种题拿去匹配正文必然命中 0，**所有中文题的覆盖率都会塌到 0.1 以下**，得出「几乎全是缺口」的假结论。
> 正确做法：**中文按 2-gram 切，英文按词切**：
> ```python
> def grams(s):
>     s = re.sub(r"[^\w\u4e00-\u9fff]+", " ", s.lower())
>     out = set()
>     for w in s.split():
>         if re.search(r"[\u4e00-\u9fff]", w):
>             out.update(w[i:i+2] for i in range(len(w) - 1)); out.add(w)
>         elif len(w) >= 3: out.add(w)
>     return out
> ```
> 语料**仍然只扫「题目标题 + slug」**（坑 4 不变），只是切词方式要换。

> **坑 36（`spec-audit.py` 整目录跑只打印前 20 条 WARN，要定位必须逐文件传参）**：脚本第 121~125 行写死了 `for p in warns[:20]`，末尾还打印「另有 N 条」。所以**整目录跑一次只能看到前 20 条**，无法判断「自己新加的题有没有引入 WARN」。
> 处置：**逐文件传参跑**（一次一个文件，WARN 数量小到能全看完），再按 `Answer#N` 的编号**对照题目顺序**判断是不是自己新增的那道：
> ```bash
> for f in docs/06.03.ai/0*.md; do
>   echo "### $f"; python3 skills/question-bank-refresh/scripts/spec-audit.py "$f" 2>&1 | sed -n '/WARN/,$p' | tail -n +2
> done
> ```
> 2026-10-22 实测：5 个改动文件的 WARN 全部是 `Answer#1`~`Answer#6` 缺「规范实现」的**历史存量**，新增的 6 道题**一条 WARN 都没有**。

> **坑 37（找官方文档子页的最短路径：先试 `llms.txt`）**：需要在官方文档站定位某个具体子页时，**先取 `https://<site>/llms.txt`**——它通常是一份全站 Markdown 索引（含每个子页的标题、描述与精确 URL），比逐个猜路径或站内搜索快得多。
> 2026-10-22 实测：`https://agentskills.io/llms.txt`（13 行）直接给出了 `Evaluating skill output quality`（`/skill-creation/evaluating-skills.md`）、`Optimizing skill descriptions`（`/skill-creation/optimizing-descriptions.md`）等子页，且这些子页**直接给 `.md` 原文**，用 `curl` 取回就是纯文本，比解析 HTML 省事得多。

> **坑 32（链接探活只看 HTTP 状态码，会漏判「迁移后的空壳页」）**：文档站搬家时，旧域名常保留一个 **返回 200 但没有正文的壳页**（JS 跳转或 meta refresh）。2026-10-21 实测：`langchain-ai.github.io/langgraph/` 返回 **200 但整页只有 757 字节**，内容是一段 "Documentation has moved" 跳转提示；真正的文档已迁到 `docs.langchain.com`。
> 后果：**只看 `curl -w '%{http_code}'` 会以为链接有效**，但读者点进去拿不到资料；而且这类页里 `grep` 不到任何正文关键词，用「搜关键词」的方式校验也会误判为「页面没这内容」。
> 处置——**探活要同时看状态码与正文体量/关键词**：
> ```bash
> for u in <url>; do
>   curl -sL -o /tmp/p.html -w "%{http_code} %{size_download} $u\n" "$u"
>   grep -oiE "<期望出现的关键词>" /tmp/p.html | sort -u | head -3
> done
> ```
> 判据：状态码 200 **且** 体积明显大于壳页量级 **且** 能 grep 到期望关键词。2026-10-21 据此把 `docs/06.03.ai/03.agent-engineering.md` 的 3 处 LangGraph 链接（含 2 处既有链接）迁到 `docs.langchain.com`。
>
> **更省事的做法：整目录批量扫**。一次跑完某个学科的外链，把「非 200」与「体积过小」两类都捞出来，比逐条点链接快得多：
> ```bash
> python3 - <<'PY' > /tmp/links.txt
> import re, pathlib
> urls=set()
> for p in pathlib.Path('docs/06.03.ai').glob('*.md'):
>     for m in re.finditer(r'\]\((https?://[^)\s]+)\)', p.read_text(encoding='utf-8')):
>         urls.add(m.group(1))
> print("\n".join(sorted(urls)))
> PY
> while read -r u; do
>   read -r code size <<<"$(curl -sL -o /tmp/lp.html -w '%{http_code} %{size_download}' --max-time 20 "$u")"
>   { [ "$code" != 200 ] || [ "${size:-0}" -lt 3000 ]; } && printf "%-4s size=%-8s %s\n" "$code" "$size" "$u"
> done < /tmp/links.txt
> ```
> 2026-10-21 实测：`docs/06.03.ai` 84 条外链里捞出 5 类问题——**2 类真坏链**（`anthropic.com/research/evaluating-llm-models` 已 404，改用 `/engineering/evaluating-ai-systems`；`sbert.net/examples/cross_encoder/applications/semantic-search.html` 已 404，改用同目录 `README.html`）、**2 类空壳页**（LangGraph、AutoGen 的站点根）、**其余是误报**。
>
> **扫出来的东西必须逐个判「真坏」还是「环境问题」，别照单全收**：
> - `iana.org/.../application/pdf` 体积只有 1.3KB —— 那是 IANA 注册表的正常体量，**不是坏链**；
> - `zustand-demo.pmnd.rs` 817 字节 —— 是 JS 单页应用外壳，**正常**；
> - `chatgpt.com`、`nist.gov` 返回 000 —— 是**本机代理节点不可达**，不是链接坏了（同 URL 在浏览器能开），**不要改**；
> - `openai.com/...` 返回 403 —— Cloudflare 拦爬虫，浏览器可开，**不要改**；
> - `dl.acm.org/doi/...` 返回 403 —— 同理。
>
> 处置准则：**只改能确证「目标资源已不存在」的链接**（404 且站内无替代路径），**不因本机网络受限或反爬就改链接**。

> **坑 38（定时任务启动时，先扫所有遗留工作区的 `git status`，别只看当天那个）**：2026-10-23 批次启动时发现，`qb-refresh-20261022` 工作区里躺着**上一轮已写完但从未提交**的 6 道题（9 个文件、+1025 行），质量很高、引用齐备，但**因为上一轮在提交前中断，工作就悬在工作区里**——既没进 `main`，也没进远端。
> 后果：如果按「建当天工作区 → 干活 → 提交」的标准流程走，这些成果会被**下一次 `git worktree remove` 静默销毁**（worktree remove 会连同未提交改动一起删掉）。
> 处置（每轮开头必做）：
> ```bash
> for d in /Users/chengle/code/github/.worktrees/qb-refresh-*; do
>   [ -d "$d" ] || continue
>   echo "=== $d"; git -C "$d" status --porcelain | head
> done
> ```
> 发现有未提交改动时：**先在它自己的分支上提交并 push 保底**（不要 `worktree remove`，不要 `--force`），再走门禁 → PR → squash 合并 → 清理。合并顺序上建议**先合旧批次再基于新 `main` 开当天批次**，避免两批都改 `docs/06.03.ai/README.md` 时撞行。
>
> **坑 39（未开采帖的差集基准要读 `references/sources.md`，不能靠记忆）**：坑 34 的「帖 id 差集」法要拿 `mianjing.json` 的 post id 全集**减去已开采清单**。已开采清单的唯一权威来源是 **`skills/question-bank-refresh/references/sources.md` 里的牛客批次表**，不是上一轮任务自己的记忆——上一轮已经开采了 6 个新帖，2026-10-23 再按记忆算差集会**重复开采同一批帖**。2026-10-23 实测：`mianjing.json` 共 385 条、**14 个 distinct post id**，扣掉已记录的 8 个后**只剩 6 个未开采**，本轮全部开采完。⚠️ **2026-10-24 复核发现该结论不成立——当时只记录了 11 个 id，仍有 3 个从未开采**（其中 `470262180567400448` 引用数高达 72，是语料池里最多的一个）。**详见坑 46。**
>
> **坑 40（信号榜条数 ≠ 可出题数，每条都要做覆盖判定）**：`zchary1106.github.io/agent-interview-hub/question-signals.html` 是 L2 面经信号站（带独立来源数、公司、轮次标注），2026-10-23 实测共 **12 条信号**，逐条与 `docs/06.03.ai/` 现有 60 题比对后：
> - **已被覆盖、直接放弃**：#1 工具边界、#3 Coding 验证、#4 Agent 评测、#5 RAG 分层定位、#6 四层职责、#8 重试幂等、#10 结构化输出、#11 Agentic RL、#12 路径震荡与无进展循环（**「无进展检测 + 循环指纹熔断」已写在既有「Agent = Model + Harness」题的执行循环一节里**）；
> - **可出题**：#2 记忆分层（→ 本轮 `{#p1-agent-memory-persistence-layers}`）、#9 链路延迟与成本（→ 本轮 `{#p1-agent-chain-latency-cost-optimization}`）。
> **结论：12 条信号里真正能出题的只有 1~2 条**。不要因为「信号很多」就规划很多题。
>
> **坑 41（链接探活要识别「Moved 空壳页」，并把 200 + 大体积当成不充分条件）**：`opentelemetry.io/docs/specs/semconv/gen-ai/` 返回 **200、体积 172KB**，但正文整页只是「**GenAI semantic conventions have moved to the OpenTelemetry GenAI semantic conventions repository**」的迁移提示——**规范的任何条目都不在页面上**。判据要再加一条：**正文里能否 grep 到期望的规范条目**（本例应有 span / metric 属性名），只有「200 + 体积大 + 标题不含 Moved」还不够。
> 同时本轮修掉两条**真漂移**：
> - vLLM 指标文档：`docs.vllm.ai/en/latest/serving/metrics.html` → **404**，现址是 `docs.vllm.ai/en/latest/usage/metrics.html`（用坑 37 的 `llms.txt` 路径一次命中）；
> - OTel GenAI 语义约定 → 迁到独立仓 `github.com/open-telemetry/semantic-conventions-genai`（该仓 README 写明覆盖 **spans / metrics / events**，并含 **MCP** 约定）。
> - **2026-10-24 追加一例**：vLLM 的投机解码文档，**`/en/latest/features/spec_decode/` 返回 200 但只有 816 字节**（空壳），真址是 **`/en/latest/features/speculative_decoding/`**（213KB），且其下还有子页 **`/acceptance_metrics/`**（讲生产环境怎么观测接受率）。**教训不变：`spec_decode` 这类「缩写路径」最容易被生成出来，但常常不存在**——**探活必须同时看体积与关键词**，只看 200 会误判。
>
> **坑 42（arXiv 日期以页面 `citation_date` meta 为准，不要凭印象写月份）**：本轮差点把 InstructGPT 记成「2022-03-16」，实际 **v1 是 2022-03-04**。一条命令核到 title / author / date 三件套：
> ```bash
> curl -sL https://arxiv.org/abs/2203.02155 | grep -oE '<meta name="citation_(title|author|date)" content="[^"]*"'
> ```
> 同一条命令还纠正了另外两处易错点：**DPO 是 2023-05-29**（不是 5 月初）、**CoALA 是 2023-09-05**、**MemGPT 是 2023-10-12**。论文**正文**里的机制细节（PPO、KL 惩罚项、CoALA 的记忆分类术语）要去 **ar5iv 全文**核：`curl -sL https://ar5iv.labs.arxiv.org/html/2309.02427`，只读 abstract 会漏掉这些。
>
> **坑 43（核证类子任务自己跑比委托可靠）**：2026-10-23 尝试把 4 组 L0 核证委托给子 Agent，**20+ 分钟零输出**，最终自己用 `curl + grep` 在几分钟内核完全部条目（见坑 42 的命令）。**核证是本任务的核心门禁，不能等一个不可观测的异步结果**；要么自己做，要么就明确接受「核不到就整条不录」。
>
> **坑 44（同一个站点的子页面 ≠ 全部：`question-signals.html` 只是 Agent Interview Hub 主站的极小子集）**：2026-10-23 用 `zchary1106.github.io/agent-interview-hub/question-signals.html`（12 条信号）选题，并据此写下「这条线索基本用尽」。**2026-10-24 发现同一个站的主站 `index.html` 才是主矿**：约 1.35MB、**50 个 `<section class="content-section">`**、展开后共 **715 条编号条目、约 500 组带答案的 Q&A**，每条带**难度（⭐）与频率（★）标注**和「参考答案」正文。**单站开出 7 道新题。**
> - **提取要点（每一条都踩过）**：
>   - `index.html` 的每个 section 里是**完整正文**；**`data-search` 属性只放约 200 字符的摘要，绝不能当正文用**——这是最容易误判「正文被截断」的地方。
>   - `new.html`（约 1.7MB）的导航是 `<button data-target="通用知识-XXX">`，它指向的正文**同样在 `index.html` 的 section 里**，不在 `new.html` 自己身上。
>   - 抽正文前必须先把 `<br>` 还原成换行、把块级标签闭合还原成换行，再剥标签；否则整篇会挤成一行，正则全部失配。
>   - 题目形态是 `N. 问题` 开头，**「参考答案：」出现在标题的下一行**（不是标题里带 `A：`）。
> - **通用做法**：遇到「某聚合站已用尽」的结论，**先把该域名下的其它页面列一遍**（`curl` 首页 + 找 `<a href>`），再决定是否放弃。
>
> **坑 45（Hub 里的题必须先过滤，否则会把 LeetCode 题和行为题录进 AI 模块）**：Agent Interview Hub 覆盖 15+ 家公司，混着大量**算法题（题干带 "LeetCode 103"）**、**公司战略题（"你对美团的 AI 战略怎么看"）**、**行为/HR 题（"怎么学习一门新技术"）**、以及**纯训练侧深度学习题（反向传播、梯度消失、CUDA warp、分布式训练）**。
> - 处置：先用一个 BAD 正则把「算法题 / 行为题 / 公司战略题」整段剔掉，**再做覆盖判定**；训练侧深度学习题**默认不录**（与既有口径一致，见 `references/sources.md` 缺口表里「数据并行 / DeepSpeed」那条先例）。
> - **更隐蔽的一种污染**：抽出来的「答案」里夹着大量 `A：` 开头的补充说明和 bullet，**它们不是题面**。只按「以问号结尾」过滤仍会混进 bullet 行——2026-10-24 实测，未过滤前 495 条候选里有一半是答案碎片；加上问号过滤 + BAD 正则后降到 **152 条真题**，再按 CJK 2-gram 覆盖度排序才拿到 7 道可录的。
>
> **坑 46（不要凭「某来源已用尽」下结论——先重算差集，再区分「没开采过」与「开采了但没价值」）**：2026-10-23 在 `references/sources.md` 写下「牛客 post id 线索**已彻底用尽**（15 个 id 全部开采过）」。2026-10-24 重算差集发现：`mianjing.json` 实际只有 **14 个** distinct id，而当时只记录了 **11 个**，剩下 3 个（`470262180567400448` **72 次引用，是语料池里最高的一个** / `c1e2eb280ad3496cb7886cd1bf75c80d` / `b234d314e00548f8883782b51c362c04`）**从未开采**。
> - 逐帖核完结论：这 3 个帖对 AI 模块**零价值**（全是前端通用 + 行为/HR 题，已被 `docs/01.js`、`docs/02.html`、`docs/05.02.vue` 覆盖，行为题按坑 5 本就不算缺口）——**但上一轮「彻底用尽」的判断本身是错的**。
> - 处置：**「线索用尽」这类结论必须用差集脚本重算后再写**，且要分两种状态记录：「**从未开采**」与「**开采了但无价值**」——后者也要写进去，否则下轮会重复挖一遍。
> - 附带修正：坑 34 / 坑 39 里写的「15 个 distinct id」也是**沿用了错误计数**，正确值是 **14 个**。
>
> **坑 47（核验模型结构时，`config.json` 是最省事的一手证据，但 Llama 系会 401）**：核「某模型用没用 GQA / MoE 开了几个专家」时，HF 的模型配置是**可机读**的最快路径：
> ```bash
> curl -sL "https://huggingface.co/mistralai/Mixtral-8x7B-v0.1/raw/main/config.json" \
>   | python3 -c "import json,sys; c=json.load(sys.stdin); print({k:c[k] for k in ['num_attention_heads','num_key_value_heads','num_local_experts','num_experts_per_tok'] if k in c})"
> ```
> 2026-10-24 实测一次拿到 `num_attention_heads=32 / num_key_value_heads=8 / num_local_experts=8 / num_experts_per_tok=2`。
> - ⚠️ **`meta-llama/*` 系列会返回 401**（Meta 仓库是 gated）——此时改用**论文里的 Table**：Llama 2 论文 Table 1 有专门的 GQA 列（34B/70B 为 ✓，7B/13B 为 ✗），arXiv HTML 版 `https://arxiv.org/html/2307.09288v2` 可直接 grep。
> - 配套：**取 arXiv 全文优先试 `https://arxiv.org/html/<id>v<n>`，比 `ar5iv` 稳**——2026-10-24 实测 ar5iv 返回 `000`（连接超时），arXiv HTML 版一次拿到 163KB 全文并 grep 成功。
>
> **坑 48（Hub 主站的公司分节用 `Q:` 格式，只按 `N.` 提取会静默丢掉整批真题）**：2026-10-25 实测，Agent Interview Hub 的**通用知识分节**用 `1. 问题` 编号，而**公司分节**（字节/阿里/腾讯/百度/美团/小红书/快手/蚂蚁/华为的「面试题与面经」与「真实面经」）用 **`Q:` / `Q1:` 前缀**，正文形如 `Q: xxx?` + 下一行 `A: xxx`。只写 `^\d{1,3}[.、]\s*(.+)$` 正则时，**所有公司分节全部返回 0 条且不报错**——提取结果 195 条 vs 补上 `Q\d*[:：]` 后 **491 条**，凭空丢掉一半真题。
> - 判据：某个分节明明有大量内容却提取为 0 条时，**先打印该分节的纯文本前 1200 字看格式**，不要急着判定「该节没内容」。
> - 配套：抽取器必须同时支持 `N.`、`N、`、`Q:`、`Q1:` 四种前缀；且**每个分节都要打印命中条数**，0 条分节要人工过一眼。
>
> **坑 49（CJK 2-gram 覆盖判定有假阴性，候选必须再做一轮关键词 grep 复核）**：坑 35 的 2-gram 相似度适合**排序**，不能直接当**判定**。2026-10-25 实测：GraphRAG 的 Local/Global Search 差异、vLLM 的 PagedAttention/Continuous Batching 这类**既有题已覆盖**的考点，2-gram 得分只有 0.30~0.33，落在 0.34 阈值下方被误列为候选。原因是 2-gram 抓不住「同义改写」（如「社区报告」vs「community report」）。
> - 配套流程：**① 2-gram 打分排序 → ② 对每个候选用 `grep -ril "<核心关键词>" docs/` 逐个复核**。今天对 16 个候选关键词逐一 grep：`EWC` 命中 12 个文件全是 `newConfig` 之类**子串误命中**，`LwF` 命中 2 个是 `callWebViewCallback`，`Decoder-Only` 命中 1 个是既有题里的**追问**（不是独立题）——这些都必须逐个打开确认。
> - 反向教训：**不要因为「grep 命中很多」就判定已覆盖**，子串误命中极常见（`EWC`/`LwF`/`Llama 2` 全中过）。
>
> **坑 50（「当前主流模型是什么架构」这类状态断言，用 HF `config.json` 的 `architectures` 字段做机读实证最省事）**：要证明「2026 年主流 LLM 仍是注意力式 Decoder-Only」，不必翻各家博客或模型卡，直接读 `config.json`：
> ```bash
> for m in "Qwen/Qwen3-235B-A22B" "deepseek-ai/DeepSeek-V3.2-Exp" "zai-org/GLM-4.6" \
>          "moonshotai/Kimi-K2-Instruct" "MiniMaxAI/MiniMax-M2"; do
>   printf "%-44s " "$m"
>   curl -sL --max-time 20 "https://huggingface.co/$m/raw/main/config.json" \
>     | python3 -c "import json,sys; c=json.load(sys.stdin); print(c.get('model_type'), (c.get('architectures') or ['?'])[0])"
> done
> ```
> 2026-10-25 实测五个模型仓全部返回 `*ForCausalLM` 注意力架构（`Qwen3MoeForCausalLM` / `DeepseekV32ForCausalLM` / `Glm4MoeForCausalLM` / `DeepseekV3ForCausalLM` / `MiniMaxM2ForCausalLM`），**没有一个以 SSM 为主干**——这一句话就足够支撑「取代没有发生」的断言，且是机读可复验的。
> - 配套：`model_type` 与 `architectures` **两个字段都要看**（`kimi_k2` 的 `model_type` 是 `kimi_k2`，但 `architectures` 却是 `DeepseekV3ForCausalLM`，说明它基于 DeepSeek-V3 架构——只看 `model_type` 会误判）。
>
> **坑 51（arXiv HTML 全文只覆盖 2023-12 之后的投稿，老论文必须走 ar5iv；且指定版本号可能命中不存在的版本页）**：2026-10-25 实测，`https://arxiv.org/html/<id>` 对 **2016 年的 EWC（1612.00796）/ LwF（1606.09282）返回 7KB 错误页**，因为 arXiv 的 HTML 渲染只对 2023-12 之后投稿开放；老论文要走 `https://ar5iv.labs.arxiv.org/html/<id>`（**但 ar5iv 可能返回空内容，需要重试**，实测同一 URL 有时 len 0、有时 55KB）。
> - 另外 **版本号不能瞎猜**：`arxiv.org/html/2307.09288v3` 返回 6KB（该版本页不存在），而 `v1`/`v2`/无版本号 URL 都返回约 1MB 全文。**先试无版本号 URL**，再回退 `v1`/`v2`。
> - 配套：判断是否拿到全文看**字节数**（正文通常 100KB~1MB），不要只看 HTTP 200；只有 6~8KB 就是错误页。
> - 另一个零成本兜底：**论文摘要页的 `citation_title` / `citation_date` 元数据**足够核「标题 + 日期 + 作者」三件套，但**机制细节**（Fisher 信息矩阵、二次惩罚、蒸馏软标签等）仍必须进全文。
>
> **坑 52（本仓库未启用 remark-math，`$...$` 是字面文本，里面的 `{` 会被 MDX 当 JSX 表达式——合法 JS 被静默吞掉，非法 JS 直接构建失败）**：2026-10-25 实测两次构建失败都栽在这里。`docusaurus.config.ts` 只配了 `remark-gfm` / `rehype-raw`，**没有 `remark-math` / `rehype-katex`**，因此：
> - `$x_{l+1} = ...$`、`$\theta_A^{*}$`、`$\mathrm{LN}(x_l)$` 里的 `{` / `}` 会被 MDX 解析成 **JSX 表达式**：
>   - 花括号里是**合法 JS**（如仓库既有的 `10^{-5}` → 被解析成数字 `-5`）→ **构建通过但渲染是错的**，`10^{-5}` 实际显示成 `10-5`，属于**既有静默 bug**；
>   - 花括号里是**非法 JS**（如 `{*}`、`{\mathrm{LN}}`）→ **构建直接失败**，报 `Could not parse expression with acorn`。
> - **写公式的正确姿势（本仓库口径）**：一律用**行内代码**表达，不要用 LaTeX 数学环境。例如 `x[l+1] = x[l] + F(LN(x[l]))`、`θ*_A`、`O(n²)`、`（Δ, A, B, C）`。既不触发 MDX 表达式解析，渲染也更像前端读者熟悉的写法。
> - **配套自检**（提交前对新增行跑一遍，围栏代码与行内代码除外）：
>   ```bash
>   python3 - <<'PY'
>   import re, subprocess
>   diff = subprocess.run(["git","diff","-U0"],capture_output=True,text=True).stdout
>   added=[l[1:] for l in diff.split("\n") if l.startswith("+") and not l.startswith("+++")]
>   INLINE=re.compile(r"`[^`\n]*`"); fence=False; hits=[]
>   for l in added:
>       if l.strip().startswith("```"): fence = not fence; continue
>       if fence: continue
>       s=INLINE.sub(" ", l).replace("<Answer>","").replace("</Answer>","")
>       s=re.sub(r"\{#[a-z0-9-]+\}", " ", s)      # 标题锚点是 MDX 合法语法，放行
>       for m in re.finditer(r"\$|\{", s): hits.append((m.group(0), l.strip()[:90]))
>   print("命中", len(hits), "处"); [print("  *", h) for h in hits]
>   PY
>   ```
>   另外**裸 `<` 也要一起扫**（MDX 会当成 JSX 标签，`<org>`、`<model>` 这类占位符 URL 必须包进行内代码，否则报 `Expected a closing tag for <model>`）。2026-10-25 实测：`huggingface.co/<org>/<model>/raw/main/config.json` 就是这么炸的。
> - **替换 LaTeX 时小心误伤既有内容**：全局 `str.replace(r"$i$", ...)` 会连**既有句子**一起改（当天就把一句「生成第 $i$ 个词」改成了「生成第 第 i 个 个词」）。替换后必须 `git diff -U0 | grep '^-'` 复查**被修改的既有行**，确认只剩有意改动。
>

> **坑 53（Hub 主站的公司分节还有两种更隐蔽的题目格式，只认 `N.` / `Q:` 会静默丢掉整批真题）**：坑 48 补上了 `Q:` / `Q1:` 前缀，但 2026-10-26 实测**仍有两类分节提取结果为 0**：
> - **格式 C（华为 / 蚂蚁 / 腾讯「真实面经-网络实录」）**：`N、` 编号（`1、` `2、` …）——比 `N.` 只差一个顿号。
> - **格式 D（美团 / 快手「面试题与面经」）**：**题面是一行裸文本**（**不以 `？` 结尾**——例如「自我介绍中阐述 AI 大模型工具在学习和实践中的作用」这种行**根本没有问号**），**后面跟若干空行 + 一行「参考答案：」**，再跟答案正文。
> - **通用解法（对上面所有格式都成立，且不用猜）**：**不要用「这一行长得像不像题目」做前置判断**——改用**锚点法**：先扫出全文所有「参考答案：」出现的位置，**再从每个位置往前找最近的一条非空行**，那条就是题面；再叠加一个「编号前缀」正则（`^\s*(\d{1,3})[.、]\s*(.+)$` 或 `^\s*[Qq]\d{0,3}[:：]\s*(.+)$`）处理无「参考答案：」的纯编号分节。
> - **判据**：任何分节提取结果为 **0 条**时，**不要判定它「没有内容」**，必须先打印该分节的**前 30 行原始文本**看格式——这是坑 48 同一条纪律的延伸（0 命中 = 格式没认出来，不是内容为空）。

> **坑 54（Hub 主站 section 的 `id` 里含中文和空格，shell 传参会被拆散 → 必须用 Python 驱动提取，不能靠 shell 数组）**：2026-10-26 实测 `section id` 形如 `section-Agentic RAG与GraphRAG深度解析`（**中间有空格**）。写成 `python3 extract.py "section-腾讯-面试题与面经" "section-Agentic RAG..."` 时，**shell 会按空格拆成两个参数**，第二个变成 `RAG与GraphRAG深度解析`，于是该分节**静默变成 0 命中**——看起来像「这个分节没内容」，实际是**参数被拆了**。
> - **修法**：**从 HTML 里直接正则抓全部 `id`**，在 Python 内部遍历，不要把 section 名当命令行参数传。判据：任何分节 0 命中时，**先确认它的 id 是不是被空格拆了**（打印 `sys.argv` 对照即可）。
> - 附带规模基线：Hub 主站 2026-10-26 实测共 **47 个 section、1165 组带答案 Q&A**（此前只开采了 19 个分节），**仍有大量未开采分节**（`*-真实面经-网络实录` 系列每个 35~53 条、`通用知识-Context Engineering上下文工程` 87 条、`通用知识-模型微调完全指南` 84 条、`通用知识-Agentic RAG与GraphRAG深度解析` 55 条）。

> **坑 55（arXiv id 不能凭记忆写：先核 `citation_title`，而且有些经典论文根本不在 arXiv 上）**：2026-10-26 实测差点把 **DiskANN** 写成 `arXiv:1906.04824`——该 id 实际是**一篇经济学论文**（"Advertising in an oligopoly with differentiated goods…"）。真相是：**DiskANN 论文根本不在 arXiv**，它是 **NeurIPS 2019** 论文（`papers.nips.cc/paper/9527-...`）。
> - **处置纪律**：凡是写进题目的 arXiv 编号，**必须先跑一遍 id→title 核对**（一条命令核一组，见坑 42），**并把 `citation_title` 一起核出来**——**title 对不上就是 id 记错了**，不能只看 HTTP 200。
> - **论文不在 arXiv 时的取证路径**：NeurIPS proceedings 走 `papers.nips.cc/paper/<id>-<slug>.pdf`；PDF 的 `/Title` 元数据与**首页正文标题可能不一致**——**DiskANN 就是反例**：PDF 元数据标题是 "**Rand\|NSG**: Fast Accurate Billion-point Nearest Neighbor Search on a Single Node"（proceedings 条目沿用旧名），**论文首页正文标题才是 "DiskANN: ..."**。两者都要写清楚，否则被追问会露馅。
> - **PDF 取证的额外坑**：PDF 字体编码会把词拆开（实测 "Fast" 被抽成 "F ast"），**搜关键词必须用「去空白子串匹配」**（先把提取文本的空白全删掉再 `count` / `find`），否则明明有却搜不到。
> - **配套**：arXiv API 也能当反查入口——`http://export.arxiv.org/api/query?search_query=ti:"<关键词>"`；但**搜不到不代表论文不存在**（Neural Information Processing Systems 的论文大多不在 arXiv），此时要回到会议 proceedings 站。

> **坑 56（凭记忆写的 arXiv id 是高危字段：年份号差一位就是完全无关的论文，必须批量逐个核 `citation_title`）**：2026-10-29 实测**同一个下午错了两个**：Plan-and-Solve 我凭记忆写成 `2205.04091`，实际 `2205.04091` 是**一篇 Weyl 拟微分算子的数学论文**（"Positivity results for Weyl's pseudodifferential calculus on the Wiener space"），真正的 Plan-and-Solve 是 **`2305.04091`**——**只差首位 `2`/`3`**；同轮另一个 `2310.06769` 也是一篇 NLS 孤子物理论文。**「年份 + 序号」型 id 尤其危险，因为差一位看起来完全合理**。
> - **配套 1（反查优先于硬猜）**：用 arXiv API 按标题反查，**不要靠记忆拼 id**：
>   ```bash
>   curl -sL 'http://export.arxiv.org/api/query?search_query=ti:%22Plan-and-Solve%20Prompting%22&max_results=5' \
>     | python3 -c "import sys,re,html; t=sys.stdin.read();
>   [print(re.search(r'<id>(.*?)</id>',e,re.S).group(1),'|',html.unescape(re.sub(r'\s+',' ',re.search(r'<title>(.*?)</title>',e,re.S).group(1))).strip()) for e in re.findall(r'<entry>(.*?)</entry>',t,re.S)]"
>   ```
>   注意 **搜不到不代表论文不存在**（NeurIPS proceedings 的论文大多不在 arXiv），此时回会议 proceedings 站。
> - **配套 2（一条命令核一组，别一条一条来）**：`for id in ...; do curl -sL https://arxiv.org/abs/$id | python3 -c "citation_title / citation_date"; done`（`citation_title` 对不上就是 id 记错了，**不要只看 HTTP 200**）。
> - **配套 3（正文数据也要核）**：题目里要写「17.9 → 56.9」这类数字，必须**进全文**用定向 grep 取（`arxiv.org/html/<id>` 对 2022/2023 年的论文实测可用；实在拿不到再走 ar5iv，见坑 51）。

> **坑 57（Hub 主站有「Q&A 型」与「指南型」两种分节，用同一套提取器会静默丢掉指南型分节的全部内容）**：2026-10-29 实测：上一轮 sources.md 记的「通用知识-模型微调完全指南 84 条 / Context Engineering 87 条」，**其实是 h3/h4 标题数**（本轮提取为 100 / 41 条标题），**不是「带参考答案的 Q&A 组数」**；用「参考答案：」锚点法去提这两个分节，只出 **1 条 / 16 条**——因为它们是**指南型**分节，内容在 `<h3 class="md-h3">` / `<h4 class="md-h4">` 标题及其正文里，**根本没有「参考答案：」**。
> - **判据**：**提取结果骤降（预期 84 实得 1）时，绝不能判定「该分节没内容」**，要先看它是哪种型：`<h3 class="md-h3">1.1 为什么需要微调？</h3>` 这类 = **指南型**（可当**概念候选**源）；`Q: xxx` + `参考答案：` = **Q&A 型**（可当**真题**源）。
> - **配套**：**两套提取器并行跑**——`hub_extract.py`（锚点法 + 编号前缀法，挖 Q&A）与 `hub_headings.py`（抓 h1~h4 标题，挖概念）。后者产出的候选**必须再过「2-gram 打分 → grep 复核」**才能进选题，不能直接出题。

> **坑 58（差集判定的 grep 复核必须大小写敏感 + 逐个打开确认，否则「假已覆盖」和「假未覆盖」两个方向都会中招）**：2026-10-29 实测两个方向都踩了：
> - **假未覆盖（大小写不敏感导致误判「已覆盖」）**：`grep -ril "ReAct"` 命中 **212 个文件**——因为 Vue 的 `reactive` 全库遍布。差点据此判定「ReAct 已被大量覆盖」而放弃选题；改用**大小写敏感**的 `grep -rn "ReAct"` 后，全库其实只有 **7 处**，且全在既有 Agent 题里，**Plan-and-Execute 确实 0 覆盖**。
> - **假已覆盖（命中的是正文 bullet 不是独立题）**：`grep -ril "Lost in the Middle"` 命中 3 个文件，**打开一看只是既有「Token 预算」题里的一个 bullet**（"注意力稀释（Needle In A Haystack / Lost in the Middle）"），**不是独立题目**——差点重复出题。
> - **配套纪律**：**grep 命中数只能当线索**。判定「已覆盖」的唯一标准是**存在同名独立题目（标题行带该锚点）**，不是「文件里出现过这个词」；命中后**必须打开看命中的是标题、正文 bullet、还是既有题的追问**。
> - **配套纪律**：**grep 命中数只能当线索**。判定「已覆盖」的唯一标准是**存在同名独立题目（标题行带该锚点）**，不是「文件里出现过这个词」；命中后**必须打开看命中的是标题、正文 bullet、还是既有题的追问**。
>
> **坑 59（Hub 主站还有第三种分节格式：「纯问题行清单」——锚点法与编号前缀法都会静默返回 0，连坑 57 的「判型」也会误判）**：2026-10-30 实测，`section-通用知识-八股文题库-DataWhale开源`（**84 行**）与 `section-通用知识-其他公司面经-快手携程等`（**276 行**）连续三轮被记为「0 命中 = 该节没内容」。实际内容极丰富（DataWhale 八股文含 VLM / RLHF / Agent / RAG / 评估五大类真题；快手携程含 **2025-03 牛客网**来源的三家真实面经），但它们**既没有「参考答案：」锚点，也没有 `N.` / `N、` / `Q:` 编号前缀**——是**纯问题行**。
> - **判据（三型判别，缺一不可）**：打印该分节**纯文本前 30~40 行**，看它是 ① **Q&A 型**（有「参考答案：」或 `Q:`）→ 用 `hub_extract.py`；② **指南型**（`h3`/`h4` 概念标题）→ 用 `hub_headings.py`；③ **纯问题行清单**（一连串问句，无编号、无答案）→ **两种提取器都拿不到**，必须自己按「行尾是问号 / 行是完整问句」抽。
> - **坑 57 的判型纪律要扩写成三型**：此前写的是「骤降时先判 Q&A 型 vs 指南型」，本轮证明还有第三型；**任何 0 命中的分节都必须打印前 30 行原文**，不能只跑两个提取器就下结论。
> - **第三型的用法**：没有参考答案 → **不能当答案源**，但**仍是合法 L2 出处**（分节内标注了原始来源链接与日期，如 DataWhale 指向 `github.com/datawhalechina/hello-agents`、快手携程标注「来源：牛客网 2025-03-21」），可当**题面线索**，答案须另找 L0 补齐。
> - **顺带发现**：`section-通用知识-其他公司面经-快手携程等` 里的**「快手 / 携程 / 比心」三家面经**逐条比对后**与既有题高度重合**（RAG 评测、上下文压缩、长短期记忆协同、文档转向量库、PGVector vs Milvus 均已覆盖）——**第三型分节也不保证有新考点**，仍要走覆盖判定。
>
> **坑 60（`hub_headings.py` 与 `candidate-score.py` 的路径是硬编码的，且 `hub_headings.py` 的 argv 语义容易踩）**：2026-10-30 实测两个坑：
> - `hub_headings.py` 第 10 行写死 `RAW = Path("/tmp/hub.html")`——**每日工作区路径不同**时必须先 `cp` 过去（`cp /tmp/hub/index.html /tmp/hub.html`），否则脚本直接 `FileNotFoundError`。
> - `hub_headings.py` 的 `only = sys.argv[1]` 是**分节过滤器**：传参会**只跑那一个分节**（坑 54 的「id 含空格被 shell 拆散」在这里会变成静默 0 条）。**要跑全站 1291 条标题就不要传参**——上一轮记的「1291 条」正是不传参时的全站数。
> - `candidate-score.py` 第 11 行写死 `DOCS = Path(".../qb-refresh-20261029/docs")`——**每日必须改**。**不要改仓库里的脚本**（它会污染提交），改用 `sed` 生成一份 `/tmp` 副本即可。
>
> **坑 61（`arxiv.org/html` 的覆盖范围比「2023-12 之后」宽得多——坑 51 的说法需要修正）**：坑 51 写的是「arXiv 的 HTML 渲染只对 2023-12 之后投稿开放，老论文要走 ar5iv」。**2026-10-30 实测该说法不成立**：
> - `https://arxiv.org/html/2103.00020`（CLIP，**2021-02**）→ **873,955 字节**全文，`citation_title` 正确；
> - `https://arxiv.org/html/1612.00796`（EWC，**2016-12**）→ **152,296 字节**全文；
> - `https://arxiv.org/html/2203.11171`（Self-Consistency，**2022-03**）→ **360,488 字节**全文。
> - **同轮 ar5iv 反而多次返回空/超时**（`ar5iv.labs.arxiv.org/html/2103.00020` 三次重试均无有效内容，`ar5iv.org/abs/...` 直接 404）。
> - **修正后的取全文优先级**：`arxiv.org/html/<id>`（**无版本号**）→ `arxiv.org/html/<id>v1` / `v2` → `ar5iv.labs.arxiv.org/html/<id>`（**需重试**）→ PDF（**去空白子串匹配**，见坑 55）。
> - **判据仍是字节数**：正文通常 100KB~1MB，**只有 6~8KB 就是错误页**（版本号页不存在时会这样）。
> - **意义**：以前因为「老论文只能走 ar5iv」而放弃的老论文（如 CLIP、EWC），现在都能直接取全文核对机制细节——**这直接打开了 VLM 一类只有 2021 年论文支撑的考点**。
>
> **坑 62（`gap-audit`/2-gram 打分会把「既有题的追问与延伸阅读」误判成缺口，必须做「考点归属」判定而非「关键词判定」）**：2026-10-30 实测两个方向都要挡：
> - **假缺口（会重复出题）**：DataWhale 的「规划能力的主流方法：CoT / ToT / GoT」与「MMLU / Big-Bench / HumanEval」在**全库 0 命中**，2-gram 打分也把它们排在低分前列——但它们分别与既有 **`{#p1-chain-of-thought-scale-threshold}`**（内含 Self-Consistency 一节，**同属「提升推理路径质量」家族**）和 **`{#p1-agent-public-benchmark-selection}`**（内含「公开榜单不能当验收信号」的完整论证）**争同一考点** → **均不录**。
> - **判定口径升级**：判断一个候选是否已有题覆盖，**不止看关键词有没有出现过，还要问「这个考点在既有题里是独立主考点，还是只是一段追问 / 延伸阅读？」**。若它在既有题里已被完整论证（而不是顺带提及），就该**并入该题的追问**，而不是另立一题。
> - **配套**：这类「看起来全新、实则与既有题同族」的候选，**最合适的归宿是写进既有题的追问链**，而不是新建题目——既保住考点密度，又不违反单一考点原则。
>
> **坑 63（`mianjing.json` 停更后，发现新面经帖的正确通道是「牛客搜索页」，不是「帖 id 差集」）**：坑 34/39/46 的「帖 id 差集」法**依赖 `mianjing.json`**，而该文件**已停更**（2026-11-05 实测仍停在 2026-10-20，385 条 / 14 个 distinct post id **全部开采过**）。此时差集恒为空——**不能用「差集为空」推断「没有新帖」**。2026-11-05 实测：**牛客搜索页本身是 SSR 渲染的，`curl` + Chrome UA 就能拿到带标题、日期与正文预览的结果列表**：
> ```bash
> UA="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36"
> curl -sL --max-time 45 -A "$UA" "https://www.nowcoder.com/search/all?query=AI%20Agent%20%E9%9D%A2%E7%BB%8F&type=all&page=1" -o /tmp/nc.html
> ```
> - **结果结构**：条目链接形如 `/feed/main/detail/<id>?sourceSSR=search`，标题在 `<a ... class="tw-cursor-pointer dy">`，**预览正文在紧随其后的 `class="feed-text ..."` 块里——预览里直接含真实面试问题片段**，因此**搜索页一次就能完成「选题 + 定位原文」两步**。本轮用 4 组关键词 × 2 页拿到 **59~65 帖**，从预览里直接读出成组真题题面。
> - ⚠️ **必须用 `feed/main/detail/<id>` 而不是 `discuss/<id>`**：本轮实测同一个 id 用 `discuss/` 形式返回 **「页面找不到了」**（404 壳页），而 `feed/main/detail/` 正常返回正文。`fetch-nowcoder.py` 两种形式都试过，**频控期时两个形式会同时返回骨架页**。
> - ⚠️ **牛客频控同样适用（坑 6 / 坑 27）**：本轮批量抓 6 个 URL，**首抓有 2 个失败**（一个 `TITLE: 牛客网 - 找工作神器` 骨架页、一个「标题正常但抽不到正文」）。**逐个 URL 抓 + 间隔 20~30 秒**才稳定。
> - ⚠️ **`fetch-nowcoder.py` 的 `--out-dir` 每次都写同一个 `post_01.txt`**：连续抓多个 URL 会**互相覆盖**，最后只剩最后一个。**必须每个 URL 用独立子目录再改名**：
>   ```bash
>   for id in <id1> <id2>; do
>     mkdir -p /tmp/nc/$id
>     python3 skills/question-bank-refresh/scripts/fetch-nowcoder.py --out-dir /tmp/nc/$id \
>       "https://www.nowcoder.com/feed/main/detail/$id" | tail -1
>     sleep 25
>   done
>   ```
> - **连带结论**：当「公开克隆仓」与「Hub 主站」两条通道都枯竭时（2026-11-05 实测：Hub 主站 `index.html` 为 **1,356,052 字节**，与上一轮记录的「约 1.35MB」一致 = 内容未变；L2 仓 `front-end-interview-handbook` 仍停在 2026-10-05、`interview-question` 仍停在 2025-09-07），**唯一还活着的真题增量通道就是「牛客搜索页」**。这条通道应写进每轮的**首选**选题顺序。
>
> **坑 64（差集分析必须区分「语料池差集」与「站点搜索」两条通道，并把「通道枯竭」写进结论）**：坑 46 要求「结论必须用差集脚本重算后再写」，但**差集脚本本身依赖一个会停更的语料池**。2026-11-05 的教训：`mianjing.json` 停更后，帖 id 差集**恒为空**，如果照流程跑一遍就会写下「牛客线索已彻底用尽」的错误结论——**而实际上同一周牛客上有大量新面经帖**（本轮光靠搜索页就挖到 8+ 个未开采的高价值帖）。
> - **纪律**：每轮结论里必须**分别写清三条通道的状态**：① 语料池差集（**注明语料池最后更新时间**）；② 站点/镜像通道（**注明字节数或 commit 号是否变化**，而不是只说「没发现新内容」）；③ **站点搜索通道（本轮是否走、命中多少）**。**只有三条都枯竭才能写「用尽」**。
> - **反例（正面确认）**：Hub 主站本轮字节数与上轮记录**完全一致** → 可以确定地说「内容未变」；而 L2 仓只能看到 commit 日期 → 只能说「两仓仍无新增」（`--depth 1` 的浅克隆本来就只有 1 个 commit，**看不到历史**，因此**「最近 5 次提交」类命令在镜像仓上无意义**）。
>
> **坑 65（本仓库既有压缩题讲的是「怎么做」，缺的是「怎么验证没做坏」——差集命中要看被追问覆盖的现状）**：2026-11-05 新出题时先按「关键词 0 命中」判定为真空白，**但逐条打开既有题才发现**：`docs/06.03.ai/05.runtime-internals.md` 的「多级记忆管理与滑动压缩机制」题**整篇没有验证/回归/评测内容**，而 `00.concept.md` 的 Token 题**追问 1 已覆盖「怎么防止关键约束被丢掉」（预防视角）**。于是「压缩的可验证性（事后检测）」是一个**真实空白**，而「压缩机制本身」不是。
> - **纪律**：判定「真空白」时，除了 grep 关键词，**必须再问一句「既有题讲的是不是同一个视角」**——预防 vs 检测、机制 vs 度量、能力 vs 成本、选型 vs 运维，这四组是最常见的「关键词不命中但考点已覆盖」的错位。
>
> **坑 66（GitHub Pages「legacy」构建器会阶段性整体失效——用「已知可构建的旧产物探针」判定是不是自己的锅，并且要敢于重试）**：2026-11-05 实测：`scripts/deploy.sh` 推 `gh-pages` 成功、`deployment-meta.json` 的 `sourceCommit` 正确、产物里新锚点全部命中，但**线上始终是上一版**。Pages 构建每次 building 约 **10~13 分钟**后 `errored: "Page build failed."`（API 只给这一句，无日志）。**共 5 次连续失败**，分别是：2 次 push 触发、1 次重跑 `deploy.sh`、1 次 API 触发、1 次**用旧产物做的探针**。
> - **决定性实验（务必先做这一步，它能把「内容问题」与「平台问题」彻底分开）**：把**上一次已知构建成功的产物**推上去再触发构建——
>   ```bash
>   cd /tmp && mkdir -p ghtest-probe && cd ghtest-probe && git init -q --initial-branch=deploy
>   git -C <repo> archive <上一次 built 的 commit> | tar -x -C /tmp/ghtest-probe
>   git add -A && git -c user.name=... -c user.email=... commit -q -m "probe: known-good artifact"
>   git push -f git@github.com:<owner>/<repo>.git HEAD:gh-pages
>   ```
>   2026-11-05 实测：**旧产物同样 errored**（还挂得更久，13.5 分钟）→ **问题与本轮内容无关，是平台侧 legacy 构建器阶段性失效**。⚠️ **探针做完必须把正确产物推回去**（`git push -f <url> <correct-commit>:gh-pages`），否则构建器恢复后线上会停在旧内容。
> - **其它排除项（都查过、全部正常，用来排除「是我产物的问题」）**：无符号链接（mode 120000）、无 100755 可执行位、最大文件 19.7 MB（`search-index.json`）、共 645 个文件 / 81.8 MB、`.nojekyll` 在位、两次产物的**文件清单完全一致**（只有 webpack chunk 哈希变）、远端镜像仓库仅 **28.57 MiB / clone 34 秒**（所以「clone 变慢导致超时」不成立）、GitHub Status 面板 Pages 显示 operational（**大面板只报大故障，覆盖不到这类退化**）。
> - **处置纪律**：① **不要**为了「让线上更新」去强推、删分支或改 `scripts/deploy.sh` 绕过；② **把正确的产物留在 `gh-pages` 上**（构建器一恢复就自动发布），确保 `deployment-meta.json` 的 `sourceCommit` 指向 `main` HEAD；③ **敢于重试**——2026-11-05 实测构建器在**约 45 分钟内自行恢复**（随后两次构建 `built` 成功，线上一次命中全部新锚点），**不要把一次失败当成永久性故障就放弃**；④ 升级到 GitHub Actions（`actions/deploy-pages`）属于**改变部署机制的口径变更**，**必须由用户拍板**，定时任务里只报告不动手。
> - **不改内容也能触发构建（首选重试手段）**：`gh api -X POST repos/<owner>/<repo>/pages/builds` → 返回 `{"status":"queued"}`。比重跑 `deploy.sh` 少一次约 1.5 分钟的构建。
> - **线上校验要分两层看**：`curl -sI <url>` 的 **`last-modified`** 早于本轮构建时间 = 拿到旧页（先看 `x-cache` / `age` 再下结论，坑 25）；**即使加了 cache-busting 查询串仍返回旧内容**，说明**源站本身就是旧的**（不是 CDN 缓存），此时应直接查 Pages 构建队列而不是继续等 CDN。
> - **查构建日志的限制**：legacy 构建的详细日志只在 GitHub Web UI 的 Pages 设置页可见，**API 拿不到**；仓库为私有时未登录的浏览器只会拿到 404 —— **不要为此去索要用户的密码 / Token**，直接按上面的排除项法在命令行侧定位即可。


>

> **坑 67（牛客搜索页的 `page` 参数不总是生效——翻页取不到新帖，必须换关键词）**：2026-11-10 实测：同一关键词抓 `page=1` 与 `page=2`，**两组返回的字节数完全一致、且 `/feed/main/detail/<id>` 的 id 集合完全相同**（`k4_p1` 与 `k4_p2` 各 235128 字节、id 集合逐个相同）。也就是说**分页参数在部分请求里被忽略或被缓存命中**——按「翻页取更多帖」的思路会**静默地重复采集同一页**。
> - 判据（每轮必做）：抓完两页后用集合比对，不要只看字节数：
>   ```bash
>   python3 - <<'PY'
>   import re
>   def ids(f):
>       t=open(f,encoding='utf-8',errors='replace').read()
>       return set(re.findall(r'/feed/main/detail/([0-9a-f]{16,40})',t))
>   A,B=ids('k_p1.html'),ids('k_p2.html')
>   print('same set:', A==B, '| new in p2:', len(B-A))
>   PY
>   ```
>   `new in p2: 0` 即判定该关键词翻页无效 → **换关键词，不换页码**。
> - 配套：**同一次批量抓里约三分之一页面只返回 6KB 骨架页**（频控，坑 6 / 坑 27）。**过滤门槛用字节数（小于 20000 一律跳过）**，否则会把骨架页当成「该关键词没有结果」——本轮 8 组关键词 × 2 页里就有 5 页是骨架页。
> - 配套：**搜索结果里混有大量 SEO 垃圾**（智能锁售后电话、集成灶售后热线、边缘云 K8s 科普等），**必须逐条看标题过滤**，只统计 id 数量会高估有效候选。
>
> **坑 68（`llm-master` 仓的 `docs/interview/llm/*.md` 是尚未开采的高价值 L2 面经源，且带答案正文）**：2026-11-10 实测，`https://raw.githubusercontent.com/youngyangyang04/llm-master/main/docs/interview/llm/20260506bytedance.md` 是**字节跳动 Agent 开发四面 21 道大模型面试题的完整解析**（32KB，含每题的参考答案正文与配图），GitHub raw 直接可取。
> - **发现路径**：坑 21 说 `mianjing.json` 的 `source_url` 指向 `github.com/youngyangyang04/llm-master/...` 时属 **L2 可用**——**那不只是「单条题面的出处」，它背后是一个可整仓开采的面经目录**（`docs/interview/llm/` 下还有多个日期文件）。
> - 开采纪律同前：**必须逐题做覆盖判定**。该文件 21 题里，大部分与既有题同族（上下文漂移、连续任务执行链路、MCP 与 Skill 分工、传统 Web 与 Agent 的差异）；本轮开出 2 道真空白——「**工具调用的安全问题（Key 泄露、敏感信息暴露）**」与「**生图/生成模型的多样性与准确性评测**」。
>
> **坑 69（arXiv id 凭记忆写错是常态而非小概率：2026-11-10 连续错两个）**：本轮把 **AlignScore** 凭记忆写成 `2305.14139`——该 id 实际是「**MoBiDICT: new 3D static models of close, synchronized binaries in hydrostatic equilibrium**」（一篇 3D 静态模型物理论文），真值是 **`2305.16739`**；另一个 `2104.06861` 被记成 TRUE / RARR，实际是一篇 **GDPR 同意管理平台**论文，真 RARR = **`2210.08726`**。两次错误都「看起来完全合理」，**只有核 `citation_title` 才拦得住**。
> - **纪律（本轮再次验证，必须每次都做）**：① 写进题目的每个 arXiv id，先跑**批量 `citation_title` 核对**（坑 42 的循环）；② 对不上或没把握的，**用 arXiv API 按标题反查**（坑 56 的 `ti:` 查询）；③ **两步都做完才算核过**。本轮正是靠①拦住 AlignScore、靠②查出正确 id。
> - 反查时注意 **`ti:"精确标题"` 查不到不代表论文不存在**（标题里有标点/连字符时要换词），此时改用 `abs:` 检索或按作者反查（坑 56 配套）。
>
> **坑 70（写「FID 需要更多样本」是不完整的——它的偏差项依赖被评估的模型本身）**：arXiv:1911.07023（Chong & Forsyth, 2019-11-16）证明 **FID 与 IS 在有限样本下是有偏估计**，且**偏差项依赖于被评估的模型**——**模型 A 得分更好可能只是因为 A 的偏差项更小**，**这个效应无法靠固定样本数消除**。arXiv:2401.09603（Rethinking FID）进一步论证 FID 会**与人类评分相悖**、**反映不出迭代式模型的渐进改进**、**样本量一变结果就不一致**。
> - 写题与答题口径：**不能只说「样本量要够」**，要说清「**有偏 + 偏差项模型相关 + 固定样本数消不掉**」三层，并给出替代路线（CMMD 等基于 CLIP 特征 + MMD 的度量）。
> - 通用教训：**凡是有「无偏估计」诉求的评测指标，都要问一句「偏差项依赖谁」**——依赖被测对象的指标，在跨模型对比时天然不可比。
> **坑 71（本机 npm 镜像滞后会让 `pnpm install` 直接失败——先查镜像有没有那个版本，再决定换源还是复用既有 `node_modules`）**：2026-11-10 实测：`pnpm install` 在本机默认 registry（`registry.npmmirror.com`）下**失败**：
> ```
> ERR_PNPM_NO_MATCHING_VERSION  No matching version found for @algolia/client-analytics@5.63.0
>   at @docusaurus/theme-search-algolia@3.10.2 → algoliasearch@5.63.0
> ```
> 根因：**`main` 上没有 `pnpm-lock.yaml`，pnpm 每次都重新解析到最新的 `algoliasearch@5.63.0`，而它依赖的 `@algolia/client-analytics@5.63.0` 镜像尚未同步**（官方 `registry.npmjs.org` 已有，镜像最高只到 5.61.0）。**这是镜像滞后，不是依赖坏了**。
> - **先诊断再动手**（一条命令区分「镜像滞后」与「真装不上」）：
>   ```bash
>   npm view @algolia/client-analytics versions --registry=https://registry.npmjs.org --json | tail -3   # 官方源有这个版本？
>   npm view @algolia/client-analytics versions --json | tail -3                                        # 镜像有吗？
>   ```
>   官方有、镜像没有 → **镜像滞后**，往下走；两边都没有 → 才是依赖问题。
> - **两条可行路径**（优先第一条，零网络等待）：
>   1. **复用长期主工作区的 `node_modules`**：`/Users/chengle/code/github/.worktrees/web-interview-main/node_modules` 是同一 `package.json`、同一 commit 装出来的完整依赖（2399 个包），在当天的临时工作区里 **做符号链接**即可：
>      ```bash
>      ln -s /Users/chengle/code/github/.worktrees/web-interview-main/node_modules node_modules
>      ```
>      ⚠️ **`node_modules/` 带尾斜杠的忽略规则不匹配符号链接**（与坑 17 的 `repos/` 同理），**`git status` 会把它显示成未跟踪文件**——所以**不要用 `git add -A`**，改为**显式 `git add <具体文件>`**。`rm -rf node_modules` 删的是**符号链接本身**，不会删到主工作区的真目录，但仍建议不要在受管 shell 里跑相对路径的 `rm -rf`。
>   2. **换官方源重装**：`pnpm install --registry=https://registry.npmjs.org`——**实测从境内解析极慢（数分钟无输出）**，适合作为兜底而非首选。
> - **部署工作区不需要重装**：长期主工作区本来就带着完整的 `node_modules`，`scripts/deploy.sh` 在那里跑 `npm run build` 即可。
> - **注意**：无论走哪条路，**`pnpm-lock.yaml` 都不许提交**（仓库既有约定）。


> **坑 72（`llm-master` 的 `docs/interview/llm/` 是一个 30 个文件的目录，此前只开采过 1 个——摸目录规模要靠 GitHub contents API，不是靠猜文件名）**：坑 68 打开了 `20260506bytedance.md` 一个文件就以为把这条通道挖尽了。2026-11-11 实测，该目录共有 **30 个文件、约 696KB**（`agent_interview.md` 43KB、`harness_interview.md` 37KB、`claude_code_deep_dive.md` 41KB、`multi_agent_communication_interview.md` / `multi_agent_harness_interview.md` / `production_agent_architecture_harness_org_talent.md` 各 25~27KB、`rag_interview.md` 28KB、`graphrag_interview.md` 27KB、`finetuning_sft_rlhf_interview.md` 29KB、`claude_code_context_window_interview.md` 29KB、`claude_code_grep_rag_interview.md` 29KB……），**此前只开采 1 个**。
> - **列目录的正确姿势**（不要猜文件名、不要爬网页目录页）：
>   ```bash
>   curl -sL "https://api.github.com/repos/youngyangyang04/llm-master/contents/docs/interview/llm" \
>     | python3 -c "import json,sys;[print(x['size'], x['name']) for x in json.load(sys.stdin)]"
>   ```
>   `size` 字段直接告诉你哪些是厚文件（厚 = 多题 + 带答案），**按 size 降序开采，优先最厚的**。每个文件直取 `https://raw.githubusercontent.com/youngyangyang04/llm-master/main/docs/interview/llm/<name>.md`。
> - **这些文件不是纯 Q&A，而是「文章体」**：正文是散文 + 小标题，问句散落在**引号块**（`"……？"`) 与「面试官问：……」里，小标题 `## N. …` 多为章节而非题目。**直接按标题抽会得到 706 条噪声**（`Phase 2：Hardening`、`CrewAI` 这类）。
>   - **有效抽法**：① 正则取带引号且以问号结尾的句子 → 159 条；② 正则取 `面试官(问|提问|会问|追问)：` 开头行 → 50 条；③ 合并去重后剩 **209 条**，其中 207 条含问号。**这 207 条才是真题候选**。
> - **提取器的题型判定仍然适用**（坑 53/57/59）：同一个仓库里既有「带参考答案的 Q&A」也有「纯概念指南」，本目录这批属**文章体 + 散落问句**型，是坑 59「纯问题行清单」的加强版。

> **坑 73（牛客搜索页的「预览正文」足以完成选题，全文抓取失败不影响本轮出题）**：2026-11-11 实测，6 组关键词里 **4 组返回 6KB 左右的骨架页**（频控，坑 6/27/67），但**成功的那一组（269KB）一次给出 16 个 post id，其中 13 个从未开采**——包括「千问 agent 社招一面」「淘天 AI Agent 一面」「字节跳动 后端 Agent 一/二面」「蚂蚁集团 AI Agent 开发面经」「阳光保险 AI 应用开发二面」等一线帖子。
> - **关键认知**：搜索结果的**预览块里直接含真实面试题片段**（坑 63 已记），所以**选题环节根本不需要全文**；全文只在需要「确认某条题面的完整表述」时才去抓。
> - **因此本轮的正确顺序是：先扫预览选出候选 → 只对最终要引用的 2~3 个帖抓全文 → 其余放弃**。这比"每轮批量抓 6 个 URL"省一个数量级的请求，也就**绕开了频控**。
> - **预览里能直接读到的题面样例**：「Agent 的记忆为什么有人选择用 Markdown 文件维护？它和 RAG 在用途、检索方式及更新成……」「追问 read tool，如果要读取一个 10 兆的文件，全放进去上下文直接爆了，你怎么解决」「claude code，codex，dsh，pi 这些主流 coding agent 在元工具的设计上有什么不同……」。
> - **配套**：坑 46 要求的「三条通道状态」里，本轮再次确认——**语料池差集恒为空（`mianjing.json` 停更）、镜像 L2 仓无新增、唯一有效通道是站点搜索**（坑 64）。**结论不要写"线索已彻底用尽"，要写"哪条通道枯竭、哪条通道本轮有效"。**

> **坑 74（「新考点」判定要分清「同域不同层」与「独立考点」——更锐的实例应归入既有题的追问，而不是另立一题）**：坑 62 只区分"独立主考点 vs 顺带提及"，本轮补上第三种形态：**同域、但落在既有题的另一层（更锐的实例）**。
> - **实例一（归为追问）**：牛客「JSON 格式符合 Schema，但内容判断错了，怎么发现？」看起来是全新的"语义校验"考点，但既有 `{#p0-structured-outputs-json-schema}` 讲的是**语法层**（软约束 vs 语法掩码），而"Schema 只保证形状、不保证事实"是**事实层**——同域、同一工具、层次不同。→ 处置：**并入该题的追问 2**（规则校验 / 交叉验证 / 溯源引用 / 抽检回归四道闸门），**不另立题**。
> - **实例二（归为追问）**：牛客「如果压缩把『不能修改生产配置』变成了『修改生产配置』，并写入长期记忆，怎么发现和避免？」比既有 `{#p1-context-compaction-verification-replay}` 的"禁止事项丢失"更锐（**否定语义反转** + **污染传播到长期记忆**）。但既有题的第一失效形态已经就是"禁止事项丢失（不要改数据库被压没了）"，并给出"把约束放进不参与压缩的固定区 + 可 grep 断言"的解法——**增量只有"更锐的实例"，不是新机制**。→ 处置：**不另立题**。
> - **判定口诀**：候选与既有题**同域**时，先问「它是**另一个层**（语法/事实、机制/度量、能力/成本、预防/检测）还是**另一个对象**？」——**另一个层** → 并入追问；**另一个对象**（不同工具、不同数据、不同阶段）→ 才值得另立题。
> - **配套**：真正值得另立题的那几道，判定依据是**全库关键词 0 命中 + 既有题里连"顺带提及"都没有**：本轮的「工具返回值自身的上下文预算」「代码检索 vs 向量检索」「记忆介质选型（文件 vs 向量库）」「Agent 写文件的并发一致性」全部满足；而「HITL 挂起/恢复」「记忆时效性仲裁」「RAG 召回质量」「Skill 粒度与路由」「Agent 与 Workflow 的选型」「多 Agent 拓扑」「Schema 强约束」全部命中既有题或与之同族。

> **坑 75（官方文档站的 `llms.txt` 旁边往往还有「每页直给 Markdown 原文」的兄弟入口，取证比 `web_fetch` 整页省一个数量级）**：2026-11-11 实测，`https://code.claude.com/llms.txt`（585 行）给出全站子页索引，而**每条索引项的 URL 后缀换成 `.md` 就直接返回该页的 Markdown 原文**（如 `https://code.claude.com/docs/en/tools-reference.md` → 90KB 纯文本）。这是坑 37 的加强版：坑 37 说"llms.txt 用来**定位**子页"，本轮补充"定位完之后**直接取 `.md` 原文**"。
> - **一条命令列全站结构**：先 `curl -sL <site>/llms.txt` 存盘，再 `grep -inE "<关键词>" llms.txt` 定位；**不要把整份 llms.txt 读进上下文**。
> - **本轮实际取到的 L0 一手页**：`tools-reference.md`（Read / Edit / Write / Grep / Glob / Bash / LSP 的行为规范与全部限额）、`context-window.md`（启动自动加载、每次文件读取的代价、压缩后大文件只回 `Referenced file`、subagent 隔离大读取）、`memory.md`（auto memory 的目录结构、`MEMORY.md` 的 200 行 / 25KB 上限与超限丢弃、四类记忆 type、写入准入）、`worktrees.md`（并行会话用 worktree 隔离、越界工具调用被阻断）。
> - **配套**：这类"限额型"事实（25,000 tokens / 256 KB / 30,000 字符 / 2,000 字符预览 / 100 个文件 / 200 行 / 25KB）**必须逐条回原文核对**——它们是版本相关的，改版就会变；引用时写"官方文档口径"并给核对入口，不要写成永恒常量。
>
> **坑 76（牛客搜索页的预览正文在 `placeholder-text` 里，坑 63 记的 `feed-text` 只是外层 `<a>` 容器）**：坑 63 说"预览正文在紧随其后的 `class="feed-text ..."` 块里"——**准确说法是：`<a class="feed-text ...">` 是外层容器，真正的预览文本在它内部的 `<div class="placeholder-text">` 里**。2026-11-14 实测：直接对 `class="feed-text[^"]*"` 做正则取块并剥标签，得到的是**空串**（因为文本在嵌套 div 里）；换成剥 `<a>` 标签后再取 `placeholder-text` 才拿到完整预览（272~480 字符）。
> - **可靠的抽取顺序**（一次拿到「标题 + id + 预览」三件套）：
>   ```python
>   ids = re.findall(r'/feed/main/detail/([0-9a-f]{16,40})', t)
>   for m in re.finditer(r'href="/feed/main/detail/([0-9a-f]{16,40})\?sourceSSR=search"[^>]*class="tw-cursor-pointer dy"[^>]*>(.*?)</a>', t, re.S):
>       pid, title = m.group(1), clean(m.group(2))
>       mm = re.search(r'id="feed-dynamic-content-%s".*?class="placeholder-text"[^>]*>(.*?)</div>' % pid, t, re.S)
>       preview = clean(mm.group(1)) if mm else ''
>   ```
> - **配套**：预览块里 `<div>` 层层嵌套，**剥标签后必须把 `&nbsp;` 也还原成空格**，否则预览里会出现 `他们要的是...&nbsp;第二，` 这种断裂。
>
> **坑 77（牛客搜索页的 id 集合在不同关键词之间大量重叠——必须全局去重，逐关键词计数会高估）**：2026-11-14 实测：3 组关键词（"Agent 沙箱 隔离" / "Agent 权限 隔离" / "多 Agent 通信 协议"）各返回 5 个 id，**并集只有 7 个**——其中 **4 个 id 在全部 3 组里都出现**，另 2 组各只贡献 1 个新 id。**坑 67 的"换关键词"策略有效（每组都带来新帖），但"每组 5 条"不等于 15 条**。处置：**先按关键词分别收集，再对 id 做全局并集**，报告里写"N 组关键词 → M 个 distinct post id（其中 K 个此前从未开采）"，不要逐关键词累加报数。
>
> **坑 78（官方 API 文档的 `.md` 直给入口在 `platform.claude.com`，`anthropic.com/engineering/*` 是 JS 渲染取不到正文）**：2026-11-14 实测三件事：
> - **Claude Code 文档索引在 `https://code.claude.com/llms.txt`**（58KB，585 行）。**注意不是 `code.claude.com/docs/en/llms.txt`——后者返回 404、0 字节**。索引里每条 URL 后缀换成 `.md` 即得该页 Markdown 原文（坑 75）。
> - **`https://www.anthropic.com/engineering/writing-tools-for-agents` 返回 200 / 230KB，但正文取不到**：页面是 JS 渲染，剥标签后 **long lines = 0**、`__NEXT_DATA__` 不存在，`curl` 只能拿到 79KB 空壳。**这类营销页不能当取证入口**。
> - **Anthropic API 文档走 `https://platform.claude.com/docs/en/<path>.md`** 直取原文（实测 `agents-and-tools/tool-use/parallel-tool-use.md` = 58KB、`implement-tool-use.md` = 41KB，均为纯文本，含代码示例与官方原话）。**取证优先选这里，不要去碰 engineering 博客页。**
>
> **坑 79（`llm-master` 的文章体里，同一个问句会出现两次——抽取必须去重，否则候选数虚高一倍）**：坑 72 给的抽取法（引号块问句 + `面试官问：` 行 + `问题：` 行）在本轮实测**会把同一问句收两遍**：因为原文往往先在正文里以独立问句行出现一次，随后又在「面试官可能会问」的引号块里复述一次。2026-11-14 实测 `agent_interview.md`：去重前 35 条、去重后约 18 条独立问句（`claude_code_deep_dive.md` 同理，29 → 15）。处置：**抽取后按归一化文本去重**（去空白 + 去标点），再进候选池；**去重后的条数才是真实题量**，拿虚高的数字做「本轮题库已采尽」的判断会误判。
>
> **坑 80（`question-lint.js` 的 WARN 只对 `system-design` 类型生效——普通题目不会因篇幅/结构被判 WARN，但 `spec-audit` 会）**：`scripts/question-lint.js` 里的 `warn(...)` 调用**全部位于 `qtype === 'system-design'` 分支内**（`SD_MULTI` / `SD_NONE` / `SD_CAP_UNIT` / `SD_CAP_NUMBER`），因此**普通 `p0/p1` 题型的题目无论长短都不会触发 question-lint 的 WARN**——「question-lint 零 WARN」这条门禁对常规题目是恒真的，**不能把它当成内容质量检查**。真正会判内容 WARN 的是 `spec-audit.py`（缺「规范实现」区块、正文过短/超长）。2026-11-14 实测：本轮新增 3 题在三个文件里的题号分别是 #28 / #17 / #30，**逐文件跑 `spec-audit.py` 确认这三个题号零 WARN**，而同文件历史题目的 WARN（#1~#6 缺「规范实现」、#14 超长）全部是存量。**新增题后要自查的是「我这个题号有没有出现在 WARN 列表里」，不是看整份文件的 WARN 总数。**
>
> **坑 81（答案里的代码示例必须自己跑一遍——本轮两段示例都带着与题目结论相反的 bug，lint 与构建全绿）**：2026-11-14 实测两处：
> - **并行分组示例**：`partitionByDependency` 用 `groups[groups.length - 1]` 当「当前只读组」，但一个有副作用的调用刚被单独 push 成组后，**下一个只读调用会被塞进那个有副作用的组**——正是该题本身警告的「副作用调用吸收只读调用」。修正：改用独立 `safeBucket` + `flushSafe()`。
> - **压缩技能淘汰示例**：按 `tokens` **升序**累加并 `break`，实际淘汰的是**最大**的技能，而官方口径是「**最老的**被丢弃」。修正：按 `invokedAt` **倒序**保留最新。
> - **两处的共同点**：bug 恰好与题目结论**相反**（题目教「副作用要单独成组」，代码却会把只读调用并进去；题目教「最老的先丢」，代码却丢最大的）。**读者会把示例当正确实现抄走。**
> - **纪律**：**答案里给出可运行代码时，必须把关键函数抽出来实际跑一遍**（Node/tsx 即可，不需要整个项目），至少覆盖「正常路径 + 边界路径」两个用例，并把跑出来的输出与题目结论对照。**lint / spec-audit / build 对代码语义零检查**——它们只看 MDX 结构与语法。
> - 与坑 31 同源：**结论要在自己的实现上跑一遍才算核过**，坑 31 管的是数学结论，坑 81 管的是代码示例。
>
> **坑 82（合并后才发现的勘误：另开分支时不要用 `git checkout <旧分支> -- <文件>`——那会把「带 bug 的旧版本」一起带回来）**：2026-11-14 实测：PR #50 合并后才发现答案示例有 bug，此时正确的勘误姿势是**从 `origin/main` 开新分支**（避免 add/add 冲突），但用 `git checkout feature/question-bank-refresh-20261114 -- docs/...` 拷文件时，**那个分支的提交里正是带 bug 的版本**（bug 当时只在本地未提交的工作区里），于是「拷文件」等于**把 bug 一起拷回来**，改动被静默回退。
> - **正确做法（二选一）**：
>   1. **先把修正提交到勘误分支再拷**——即在旧分支上 `git commit` 修正 → push → 再从 `origin/main` 开勘误分支 → 用 `git cherry-pick` 或 `git diff <旧分支>^ <旧分支> -- <文件> | git apply` 只取差异；
>   2. **或直接在勘据分支上重新 `edit` 那几段代码**（改动小的时候最省事）。
> - **判断依据**：`git checkout <分支> -- <文件>` 取的是**分支的提交内容**，不是工作区内容。**凡是「改动还没提交」时，别指望 `git checkout` 能把它带过去。**
> - **配套**：勘误 PR 合并后**必须重跑部署**（本轮因示例带 bug 已上过一次线，勘误合并后又部署了第二次），否则线上仍是有 bug 的版本。
>
> **坑 83（线上校验锚点时，**每个锚点必须查它实际所在的那一页**——一锅端查同一个页面会误判成「部署失败」）**：2026-11-14 实测：部署后用同一个 URL（`/docs/ai/agent-engineering/`）去 grep **三个**锚点，其中两个返回 0，于是差点误判「部署失败」。实际上三个锚点分属**三个不同的内容页**（`agent-engineering` / `runtime-internals` / `protocols-ecosystem`），逐页查**全部命中**。
> - **正确流程**：① 先从本地构建产物确认「锚点 → 页面 URL」的映射（`ls build/docs/ai/` 看实际生成的目录名，**别按文件名猜 slug**）；② 再对**每个锚点**在**它自己那一页**上带 cache-busting 查询串 grep `id="<锚点>"`；③ 索引页（`/docs/ai/`）也要单独查一遍。
> - **坑 25 的补充**：坑 25 说「五个锚点都要逐个查，且以内容页为准」——本轮补充**「逐个查」还包括「逐页查」**。用 `?cb=$RANDOM` 查询串能同时绕开 CDN 缓存，是本轮唯一一次就拿到正确结论的手段。
> - **反例留档**：同一个部署（Pages 构建 `built` 成功），第一次查 `last-modified` 返回 **Nov 10**（旧页），带查询串再查就是 **Nov 13**（新页）——**CDN 与源站都不是问题，是查询串命中了不同缓存键**。

> **坑 84（答案代码示例里的「比较维度」必须与正文说的维度同名同义——用「顺手更好算的代理量」会把结论写反）**：2026-11-15 实测，写「生产轨迹 → 偏好对」示例时，正文明确说「**步数只作同分时的 tie-breaker**，质量维度是正确性 / 可验证性」，但代码里把比较量写成了 `steps.filter((s) => s.ok).length`（**成功步骤数**）。跑用例立刻暴露：一条 **12 步但只命中 1 条关键事实**的轨迹，永远赢过一条 **3 步且命中 3 条关键事实**的轨迹——**代码与正文结论正好相反**。
> - 根因：**步骤数是「长度维度」，不是「质量维度」**；质量维度必须是标注集给出的量（本例是 `verifiedFacts` 关键事实命中数）。顺手用「更好算的代理量」是这类 bug 的高发区。
> - 纪律：答案里写「按 X 维度排序」时，**代码里比较的量必须与 X 同名同义**，不能另换代理量；并且**必须有一个专门打反向的用例**（本轮用例 F：长轨迹步数多但事实少 → 断言短轨迹胜出）。
> - 与坑 81 同源：坑 81 管「代码 bug 与结论相反」，本条管「bug 从哪来」——**结论写对了，代码照样能反着实现**。

> **坑 85（给既有题追加内容会撞上 `spec-audit.py` 的 4000 字隐性闸门——只跑整目录看不到是哪一条引入的）**：2026-11-15 实测，给既有的 `{#p0-rag-recall-quality-rerank}` 追加「多路召回分数融合 / RRF」一节 + 一个追问 + 两条延伸阅读后，该题正文（**去围栏代码、去空白后**）从约 3800 涨到 **4463**，**新引入一条 `Answer#13 正文 4463 字，超长（注水）` WARN**；而 `origin/main` 基线该文件只有 4 条 WARN 且**不含超长**。**ERROR 级检查不会报，question-lint 也不会报**（坑 80：普通题型的 WARN 恒不触发）。
> - 判据：`spec-audit.py` 的 `MAX_CHARS = 4000`，`MIN_CHARS = 300`（脚本第 41~42 行），计数对象是 `re.sub(r"\s+", "", outside)`（**围栏代码块不计入**）。
> - **纪律（关键）**：**给既有题追加内容后，必须逐文件跑 spec-audit 并与基线对比 WARN 条数**，不能只看「ERROR 全过」就收工。基线的取法：
>   ```bash
>   mkdir -p /tmp/base/docs/06.03.ai
>   git show origin/main:docs/06.03.ai/<file>.md > /tmp/base/docs/06.03.ai/<file>.md
>   python3 skills/question-bank-refresh/scripts/spec-audit.py /tmp/base/docs/06.03.ai/<file>.md
>   ```
> - **压缩手段的优先级（实测有效）**：① 压 bullet 的措辞（把长句拆成短断言）；② 压表格的「说明」列；③ 删掉与延伸阅读重复的描述；④ 删 bullet 本身（**不要删代码**——代码是这题的价值所在）。本轮用 ①~③ 把 4463 压到 3982，**内容要点一个没丢**。
> - 配套：新增题同样受这条约束——本轮三道新题初稿里有两道分别 4118 / 4135 字，同样靠压缩措辞降到阈值内。

> **坑 86（经典 IR 论文多在 arXiv 之前或不在 arXiv 上，凭印象拼 arXiv id 必然错——本轮 RRF 的教训）**：2026-11-15 实测，写「多路召回分数融合」时凭印象给 RRF 拼了个 arXiv id `2305.17439`，**实际是一篇数学论文**（"Remarks on the Levi core"）；RRF 的真实出处是 **Cormack / Clarke / Büttcher 的 SIGIR 2009 论文**（University of Waterloo + Google），**根本不在 arXiv 上**（见坑 55 的取证路径）。
> - 取证：论文 PDF 在 `plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf`（66KB），**PDF 元数据 `/Title` 是内部名 `sigir_main.dvi`**，**论文首页正文标题才是正式标题**《Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning Methods》——**坑 55 的「认正文标题」规则再次生效**。提取时仍需**去空白子串匹配**（PDF 字体编码把词拆开）。
> - **规律**：**2009 年前后的 IR / 检索类经典论文大概率不在 arXiv**（arXiv 的 cs.IR 覆盖晚得多），**这类题不要先猜 arXiv id**，应直接走会议 proceedings（SIGIR / KDD / ACL Anthology / NeurIPS）。
> - 工程侧 L0 另有现成实现可引：**Elastic 官方 RRF 文档**给出 `rank_constant` **默认 60**、须不小于 1、**各子检索器等权**、**至少两个子检索器**——**实现文档往往比论文更适合写进「怎么落地」这一层**。

> **坑 87（「未开采帖很多」≠「要抓很多全文」——预览选题 + 定点抓全文，是绕过牛客频控的关键节流）**：2026-11-15 实测，本轮 6 组关键词里 3 组被频控成 6KB 骨架页，成功的 3 组共得 **45 个 distinct post id，其中 39 个从未开采**。若按「39 个都抓全文」执行，必然撞上频控；而**实际只抓了 4 个全文**（`f2995b76` 淘天二面 / `bab2ccabb` 小红书一面 / `0d7eda07` RAG 八股 / 另 1 个），**选题靠的是搜索页预览**（坑 73 的结论再次验证：预览里直接含真实面试题片段）。
> - **抓取节流的正确姿势**：**① 预览扫一遍所有候选 → ② 只对最终要引用的 2~3 个帖抓全文 → ④ 其余放弃**。本轮 4 个帖的抓取（含 22~30 秒间隔）约耗时 2 分钟。
> - **坑 27 的重试再次验证**：小红书帖首次抓取只拿到 **184 字节**（标题正常但正文为空），**同 URL 隔约 60 秒重试即拿到 5695 字节正文**；RAG 八股帖首次 **9 字节**（连正文都没有），重试拿到 **7700 字节**。**失败形态是「抽不到正文」而非「抽到错误内容」，因此重试即可，不必换源**。
> - 配套（坑 63 已记但易错）：`fetch-nowcoder.py` 的 `--out-dir` **每次都写同一个 `post_01.txt`**——**每个 URL 必须用独立子目录**，否则后一个覆盖前一个。本轮用 `/tmp/nc/<id>/` 逐个落盘，零覆盖。


> **坑 88（MCP 的游标分页只覆盖 list 操作，`tools/call` 没有游标字段——别把分页语义直接套到工具调用上）**：2026-11-20 实测：MCP 规范 `server/utilities/pagination.mdx` 的「Operations Supporting Pagination」只列了 `resources/list`、`resources/templates/list`、`prompts/list`、`tools/list` **四项**；而 `schema.mdx` 的 `CallToolRequestParams` 只有 `_meta`、`inputResponses`、`requestState`、`name`、`arguments`——**没有任何游标字段**。
> - 后果：写「把既有接口工具化」的题时，若照搬「MCP 分页 = 不透明游标」的口径，就会写出「`tools/call` 支持游标翻页」这种**协议上不存在的能力**。
> - 正确口径（三选一，按优先级）：① **工具自己签发不透明游标**并作为普通入参，且 description 必须写明「服务端签发、必须原样回传、不得自行构造或递增」；② **服务端直接裁剪结果**并提示模型缩小查询范围（加 `groupBy`、拆日期区间）；③ **绝不把 `page` / `limit` 当成模型可自由填的语义参数**。
> - 核对入口：`repos/specification/docs/specification/2026-07-28/server/utilities/pagination.mdx`、`.../schema.mdx`（`CallToolRequestParams` 节）。
>
> **坑 89（牛客频控的恢复时间比想象的长：25~30 秒的重试间隔不够，70 秒以上才实测恢复；而「预览」已经足够当题面证据）**：2026-11-20 实测：同一批 4 个 URL，`a0306a04`（淘天 AI Agent 一面）首抓即拿到 4.3KB 正文；而 `1bc42e6a`（字节交易与广告面经）连续 4 次抓取返回 **186~230 字节**（间隔 25~32 秒，**全部失败**），改为**每 70 秒重试**后第 1 轮即恢复到 11.8KB；`53ccfc01`（快手商业化）第 2 轮恢复到 8.7KB。
> - 判据分层：`TITLE: 牛客网 - 找工作神器` = **整页骨架**；**标题正常但正文只有几百字节** = **抽到了壳、尚未恢复**。两者都**不是「该帖无价值」**。
> - 纪律：**抓不到全文不等于选题作废**——搜索页预览里已含完整题面（坑 73 再验证，本轮 6 个新 id 里 3 个只靠预览就完成了选题），可以直接把「预览原文」当出处引用，并在报告里注明「题面取自搜索页预览」。**不要因为抓不到全文就放弃一整批选题。**
> - 配套：**同一场面试常有两个帖子**——本轮淘天 AI Agent 一面同时出现 `a0306a04`（题号清单 1~22）与 `61fada08`（追问清单），**内容互补但 id 不同**。**两个 id 都要记进台账**，否则下轮会把同一场面试当成新帖重挖。
>
> **坑 90（判断「MCP 有没有新版本」只能看已发布版本目录，`draft/` 不是版本号）**：2026-11-20 实测：`repos/specification/docs/specification/` 下有 `2024-11-05 / 2025-03-26 / 2025-06-18 / 2025-11-25 / 2026-07-28 / draft` 六个目录。**`draft/` 只是累积未发布变更，它不是「下一个版本号」**——它下面也有 `changelog.mdx`，很容易被误读成新版本。
> - 本轮镜像 HEAD（2026-11-19）的提交是 `sep(SEP-3415): Events Extension`，属 **draft 侧变更** → **最新已发布版本仍是 2026-07-28**，题库基线无需改。
> - 纪律：核「MCP 当前版本」时**只认已发布版本目录 + 该版本的 `changelog.mdx`**；`draft/changelog.mdx` 的条目**不能**写成「新版本特性」。
>
> **坑 91（本轮再次验证：镜像刷新脚本「大量触发看门狗」不等于镜像坏了——健康度要看各仓最后提交时间）**：2026-11-20 实测 `refresh-sources.sh` 的 update 阶段有 **10 余个仓触发 `CLONE_TIMEOUT` 看门狗**，日志里满屏 `Terminated: 15`，看起来像整轮失败；但刷新后关键 L0 仓全部是当日——`specification` 2026-11-19、`whatwg-html` 2026-11-19、`vercel-ai` 2026-11-19、`openai-agents-python` 2026-11-18。**判据仍是坑 19 那条：看各仓 `git log -1 --format=%cs`，不看脚本是否跑完。**
> - 附带：**L2 题库仓仍无新增**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05），连续多轮如此——真题增量只能走面经帖通道。


> **坑 92（`llm-master` 仓有两种 frontmatter：只有部分文件带结构化 FAQ，问句抽取器必须先判型再抽）**：坑 72 给的抽法（引号块问句 + `面试官问：` 行 + `问题：` 行）在本轮实测**对 5 个文件全部返回 0 条**，但内容极丰富——原因是这批文件用的是**另一种结构**：`---` frontmatter 里的 `faq:` 列表，形如
> ```yaml
> faq:
>   - q: "Agent Loop 到底在循环什么？"
>     a: "不只是'思考-行动-观察'。……"
> ```
> - 一条命令抽出来：`re.findall(r'^\s*-\s*q:\s*["\'](.+?)["\']\s*$', t, re.M)`（2026-11-26 实测：`loop_engineering_interview.md` 5 条、`graph_engineering_interview.md` 4 条）。
> - ⚠️ **但 FAQ 不是通用的**：`agent_drift_hallucination_interview.md` / `agent_hybrid_routing_interview.md` / `graphrag_interview.md` 的 frontmatter **只有 title/description，没有 faq**，这几个仍要靠正文抽取。**所以顺序是「先看 frontmatter 有没有 faq → 有就抽 faq，没有再按坑 72 抽正文」**，而不是反过来。
> - 这正是坑 59「0 命中 = 格式没认出来，不是内容为空」的又一次实例——**0 条时永远先打印文件头 20 行看格式**。

> **坑 93（扩展类协议能力的正文不在主协议仓里——查「某能力在不在核心规范」要先定位它在哪个仓）**：MCP 的 `tasks` 扩展正文**不在** `modelcontextprotocol/specification` 仓里，而在**独立仓 `github.com/modelcontextprotocol/ext-tasks`**（`specification/2026-07-28/tasks.md`）。2026-11-26 实测：`specification` 仓里搜 `tasks` 只有 `docs/specification/2025-11-25/basic/utilities/tasks.mdx`——**那是被移出核心前的实验版**，语义完全不同（阻塞式 `tasks/result`，与新版「`tasks/get` 轮询 + `tasks/update`」相反）。**照着旧路径核对，会写出与当前规范相反的答案。**
> - 判据：查某能力时，**先确认三件事**——① 它在核心规范还是在扩展（看 `2026-07-28/changelog.mdx` 的「移出核心 / 改为扩展」条目）；② 若在扩展，去**扩展自己的仓**找正文；③ 扩展仓的路径从 `modelcontextprotocol.io/extensions/<name>/overview` 的仓库链接拿（扩展 overview 文档本身通常只有摘要，**细节在仓里的 `specification/<version>/<name>.md`**）。
> - 配套：`repos/specification` 这个镜像**只覆盖主协议仓**，覆盖不到扩展仓——所以扩展类取证要联网取。

> **坑 94（多态结果的判别式有「缺失即默认」的兼容规则，客户端不能只判 `resultType`）**：MCP 基础 schema 里 `Result` 带 `resultType: string`，规范原文写明：「**服务端实现的是更早的协议版本（不含 `resultType`）时，客户端 MUST 把该字段缺失当作 `"complete"` 处理**」。2026-11-26 实测这行写在 `schema.mdx` 的 `Result` 注释里，很容易漏读。
> - 后果：客户端若写成 `if (result.resultType === 'task') {…} else { /* 当成完整结果 */ }`，在**老服务端**上恰好是对的（字段缺失 → 走 else）；但若写成 `if (result.resultType !== 'complete') { 当成 task }`，**老服务端会被误判成任务句柄**。**判别方向写反，老服务端上的每一个结果都会被当成待轮询的任务。**
> - 正确写法：显式按「**有 `resultType` 且等于 `"task"`** → 句柄；**有 `resultType` 且等于 `"complete"`** → 完整结果；**字段缺失** → 按规范当作 `"complete"`」三分支。

> **坑 95（给既有题加内容后，spec-audit 要与 `origin/main` 基线做「WARN 集合 diff」，不要靠人工数题号）**：坑 80 说「新增题后自查我这个题号有没有出现在 WARN 列表里」，坑 85 说「逐文件跑 spec-audit 并与基线对比条数」——但**逐条数题号在给既有题追加内容时不可靠**：追加会改变该文件后续题的 `Answer#N` 编号，WARN 跟着漂移；且**基线里本来就有的超长 WARN 会与新引入的混在一起**。
> - 2026-11-26 实测：`04.protocols-ecosystem.md` 基线 6 条 WARN、当前 6 条，**逐条明细完全一致**（含一条基线就有的 `Answer#14 正文 4805 字，超长`）——说明本轮新增的 1 道题（3432 字）与给既有路由题加的追问（2086 → 2725 字）**都没引入新 WARN**。光看「当前 6 条」会误以为超长是新引入的。
> - **可直接抄的 diff 做法**（一条命令出结论）：
>   ```bash
>   mkdir -p /tmp/base/docs/06.03.ai
>   git show origin/main:docs/06.03.ai/<file>.md > /tmp/base/docs/06.03.ai/<file>.md
>   for f in <file1> <file2>; do
>     b=$(python3 skills/question-bank-refresh/scripts/spec-audit.py /tmp/base/docs/06.03.ai/$f.md 2>&1 | grep -cE "Answer#")
>     c=$(python3 skills/question-bank-refresh/scripts/spec-audit.py docs/06.03.ai/$f.md 2>&1 | grep -cE "Answer#")
>     echo "$f: baseline=$b current=$c"
>   done
>   ```
>   **条数相同还不够**——再把两边的 WARN 明细各打一遍**逐行比对**，确认是同一批（`Answer#` 编号相同、描述相同），而不是「一进一出恰好抵消」。
> - 附带口径：新题正文（去围栏代码、去空白后）要 **300~4000 字**；本轮三道新题分别 **3432 / 2821 / 2824 字**，均在阈值内。

> **坑 96（凭记忆写 arXiv id 不是「偶尔记错一个」，而是「同一批集体记错」——本轮 5 个 id 里 3 个全是无关论文）**：2026-11-27 实测：多跳检索题要引 5 篇 arXiv（IRCoT / Self-Ask / HyDE / Query2doc / Query Rewriting for RAG），凭记忆写的 5 个 id 里有 **3 个核出来是完全无关的论文**（`2210.02450`、`2107.11400`、`2211.12533`）——**错的全在「年份位 + 序号位」上，且每一位单独看都像真的**。Self-Ask 凭记忆是 `2210.02450`，**实际是 `2210.03350`**（序号位差一位数字，完全是两篇）。**这说明「凭记忆写一批 id」是系统性错误模式，不是偶发手滑**——只要一次没核，后面几条的信心也会被污染。
> - **两步核对流程（缺一不可）**：
>   ```bash
>   # 第一步：批量核 citation_title，title 对不上就是 id 错了（坑 42 / 56）
>   for id in <id1> <id2> <id3>; do
>     curl -sL https://arxiv.org/abs/$id | grep -oE '<meta name="citation_(title|date)" content="[^"]*"'
>   done
>   # 第二步：核不上或没把握的，按标题反查（别硬凑一个像模像样的 id）
>   curl -sL 'http://export.arxiv.org/api/query?search_query=ti:%22<精确标题>%22&max_results=5' \
>     | python3 -c "import sys,re;t=sys.stdin.read();print('\n'.join(re.findall(r'<id>http://arxiv.org/abs/([^<]+)</id>\s*<title>([^<]+)</title>',t,re.S)))"
>   ```
> - **配套纪律**：**宁可少引一篇，也不引一篇没核过的**。本轮核出 3 篇无关论文后**直接弃用**，宁可让那一段只引已核的 2 篇。

> **坑 97（新题初稿普遍冲破 4000 字闸门，裁剪要按「先删重复 → 再删冗余措辞 → 最后才动核心段落」的顺序，且每改一轮就重量一次）**：2026-11-27 实测：三道新题初稿分别 **4306 / 4109 / 4200 字**，全部触发 `spec-audit` 的「超长（注水）」WARN。裁剪时若**上来就砍核心段落**，会丢掉考点；若**只改措辞**，又容易连裁三四轮还差几十字。
> - **有效顺序**：① **先删「重复出现的同一份清单」**——正文的「原理解析」与「面试官视角·加分项」常把同一份清单讲两遍，删括注那份；② **再删「常见误区」里与「必答」重复的条目**（例如「裸工具名 deny 与带 spec deny 的区别」已在必答③里讲过，误区⑥是纯重复）；③ **再压追问链的答题切入点**（追问的「现象 + 判据 + 处置」三段里，现象常与正文重述）；④ **最后才动原理解析**，且**只删修饰语与重复定语，不删机制本身**。
> - **每改一轮就重跑量字数**，不要靠估算：
>   ```bash
>   python3 skills/question-bank-refresh/scripts/spec-audit.py docs/06.03.ai/<file>.md 2>&1 | grep -E "超长|ERROR"
>   ```
>   实测本轮 Q1 从 4306 → 4031 → 4017 → 达标，**三轮才压下去**；估算「我删了 200 字肯定够了」会连栽三轮。
> - **别误伤基线**：同一次输出里出现的 `04.protocols-ecosystem.md` `Answer#14 正文 4805 字，超长` 是**基线就有的存量**（坑 95 的 diff 已确认），**不要为了「本轮零 WARN」去改历史题**。
> - **2026-11-30 补充的两个高收益削减点**：① **「延伸阅读」里链接描述的括号注释**——括号内几乎都是正文的重复（`(Modern / Legacy / Dual-era、降级重试)`、`(工具名唯一性范围、授权范围、list_changed、outputSchema)`），**括号内容与正文重复时删括号最划算**（本轮 5 条链接省 ~88 字）；② **「与既有题的边界」这类元叙述整节**——它在「面试官视角」与「延伸阅读」里通常已被复述，**整节删掉不损失考点**（本轮省 64 字）。另：**量字数的脚本必须取锚点之后的第一个 `<Answer>`**（`t.index('<Answer>', i)`），向后搜会跨到下一题、把两题字数算到一起，**字数虚高几十到几百**。

> **坑 98（牛客搜索页的预览可直接当题面证据，但预览里混着站点自己的「💡考察点」后缀，抄进题目要剥掉）**：2026-11-27 实测：搜索页预览里既有**真实面试原话**，也有牛客站点的结构化标注，例如
> ```
> 怎么量化评估Agent输出结果的好坏？ 💡考察点：自动评测+人工评测体系、评估维度 15. 正向样本good case和错误bad case，会不会回流到数据集做迭代？...
> ```
> - **「💡考察点：……」是站点标注，不是面试官问的**，抄成题目时**只取问句本身**；否则读者会以为被问方要回答的是「考察点」那一串。
> - **预览的中间常夹着题号与省略号**（`…` 表示页面折叠），**不要把省略号当成原文的一部分**写进题目。
> - **同一场面试会出现两个不同 post id**（本轮 `4342f2fc` 与 `bd7018db` 都是「携程一面｜Agent 项目连环拷打」），**差集法算「未开采」时两个都要记账**，否则下一轮会把其中一条当成新帖重开一遍（与坑 89 同源）。

> **坑 99（语料池差集脚本的题面字段是 `q` 不是 `question`——用错字段会把「全部已开采」误判成「这批记录题面全空」）**：2026-11-30 实测：`mianjing.json` 每条记录的字段名是 **`q`**（题面）、`postId` / `id`（帖子标识）、`source` 等；按 `r['question']` 取会全部拿到 `undefined`，脚本输出「题面为空」而**实际题面都好得很**。**判据：写取字段逻辑之前，先打印一条记录的 `list(r.keys())`。** 本轮差点因此把「差集恒为空 = 语料池已枯竭」误报成「语料池异常」。

> **坑 100（`llm-master` 的 `docs/interview/llm/` 下有一个从未开采的 `company/` 子目录——只按已知文件名清单拉，会整年漏掉这个通道）**：2026-11-30 实测：该目录**顶层 29 个文件早已反复开采**，但其下**还有 `company/` 子目录（10 个文件）此前从未被任何一轮取用**，内容是快手 / 米哈游等公司的 Agent 面试记录（含「MCP 与 Function Calling 的边界？」「MCP、CLI、直接 API 怎样选型？」等一线问法）。**做法**：采集前用 GitHub Contents API **把目录列全**（对目录返回条目列表，名字 + size），而不是照着已知文件名清单下载——**目录结构会变，子目录是新增内容的主要来源**。

> **坑 101（用 heredoc / 脚本批量写中文会偶发把单个汉字写成 U+FFFD，三道门禁全绿也检不出）**：2026-11-30 实测：用 Python heredoc 批量写入中文时，`03.agent-engineering.md` 有一处「答题切入**点**」被写成替换字符 `U+FFFD`。`question-lint.js`（查锚点与重复）、`spec-audit.py`（查 TOC 纯净度 / MDX 转义 / 字数）、`npm run build`（查 MDX 能否编译）**三者全绿**——因为 `U+FFFD` 是**合法字符**，只是显示成一个黑菱形问号。**必须单独扫**：`grep -rn $'\ufffd' docs/ contributors/ skills/`（或 Python 逐行 `'\ufffd' in line`），命中后**按上下文补回原字**，别拿替换符顶替。
> - **本文件自己不要写进字面的 U+FFFD**——否则每轮扫描都会命中这条示例，**扫描器就废了**；一律用「`U+FFFD`」「黑菱形问号」这类**文字描述**代替字面字符。

> **坑 102（Markdown 表格中间插一个空行就会把表格截断——lint / spec-audit / build 全都不报错，但线上渲染成裸管道文本）**：2026-11-30 实测：往 `contributors/authoritative-sources.md` 的版本基线表追加 4 行时，编辑操作在行与行之间插了空行。GFM 里**空行会终止表格**，后面的 `| ... |` 因为缺「表头行 + 分隔行」会被当成普通段落，**原样渲染出竖线文本**。**做法**：新增表格行必须与既有行**紧邻**；改完检查「表头行 → 表末行」之间是否还有空行。**三道门禁都查不出来，只能靠肉眼看 diff**。
>
> **2026-12-17 复现补充（本条最常见的触发姿势：用 `edit` 在表格末尾追加行）**：本轮用 `edit` 把新行插在「表末行 + 两个空行 + 后续段落」之间——**新行因此落在表格之外**，线上被渲染成一段带竖线的裸文本（`<p>| Agent 沙箱抽象层…</p>`），**三道门禁照样全绿**。→ **两条纪律**：① **用字符串替换在表格末尾追加行时，锚点必须紧邻表格最后一行**（把「表末行 + 空行 + 段落」当锚点就会出事）；② **上线前必须用渲染器当裁判数 `<td>`**（坑 152 的 `gh api markdown`）——本轮修前该表 137 行、**新行不在 `<tr>` 里**，修后新增 3 行 × 4 列 = **12 个 `<td>`**，才算数。

> **坑 103（题库里的代码示例必须抽出来实跑——示例与正文结论相反时，三道门禁同样全绿）**：2026-11-30 实测，本轮 3 处真 bug：
> - **控制图示例的 `run()` 会死循环**：它用 `route(s)` 的返回值判断分支，但 `route()` 对 `kind === 'doc'` 返回 `['search_spec']`，`run()` 却只要分支里含 `search_code`/`search_spec` 就**把两路都跑一遍**（doc 任务也去检索代码）；更致命的是 `s.kind` 始终是 `'code'` → **每轮循环都重新扇出检索，永远走不到人工闸**，而正文第 3 点恰恰在讲「人工拒绝 → 局部回到 fix」。
> - **Skill 冲突示例的优先级裁决一次都没跑到**：`detectConflicts` 按 `` `${scope}:${dimension}` `` 分组 → 同组内作用域必然相同 → `winner.scope` 与 `losers[0].scope` **永远相等** → `needHuman` 恒为全部、`effective` **恒为空**，正文「优先级链自动裁决」这条结论在代码里根本没实现。
> - **句柄示例的实现与文案不一致**：过期写成「创建后固定 24h」，错误文案却写「24 小时不活动即过期」；且 `store.get(handle, callerPrincipal)` 已在存储层按调用者过滤，后面的 `basket.owner !== callerPrincipal` 是**永远走不到的死代码**。
> **做法**：把代码块**机械剥离 TS 类型**（`interface` / `type` / 泛型 / 内联对象类型；注意 `=>` 里的 `>` 不能当泛型闭合、`Date.now()` 不能当类型注解）后在 Node 里跑，**至少覆盖「正常路径 + 边界路径 + 拒绝/异常路径」三个用例**，把实际输出与正文逐条对照；**发现矛盾就改代码，不是改结论**。**lint / spec-audit / build 对代码语义零检查。**

> **坑 104（从 `origin/main` 开分支时 upstream 会被自动设成 `main`，裸 `git push` 会直推 main、绕过 PR）**：2026-11-30 实测：`git checkout -b feature/xxx origin/main` 之后，`git rev-parse --abbrev-ref @{u}` 返回 **`origin/main`**（Git 记住了起点分支）。此时裸 `git push` 的 refspec 是 `HEAD:refs/heads/main`——**当天工作会直接被推到 main**。**做法**：push 一律写显式 refspec `git push origin HEAD:refs/heads/<branch>`，push 成功后用 `-u` 把 upstream 改到自己的分支；**推之前先 `git config --get branch.<name>.merge` 看一眼**。


> **坑 105（`llm-master` 的 `company/` 子目录与「顶层 FAQ」是两种题型，抽取前必须先判型——frontmatter 有 `faq:` 就抽 faq，没有再按坑 72 抽正文）**：2026-12-01 实测，`llm-master` 的 `docs/interview/llm/` **顶层 29 个文件早已反复开采**，但其下**还有 `company/` 子目录（10 个文件）此前从未被任何一轮取用**，内容是快手 / 米哈游 / 理想 / 百度 / 美团等公司的 Agent 面试记录（含「MCP 与 Function Calling 的边界？」「三五个字的 Query 怎么和一两百字的 Chunk 比较？」「知识库更新后，旧向量如何失效？」等一线问法）。**列目录要用 GitHub Contents API 把子目录也列出来**（`curl -sL "https://api.github.com/repos/youngyangyang04/llm-master/contents/docs/interview/llm/company"` 返回带 `size` 的清单），**不要照着已知文件名清单下载**。
> - **两种题型必须分开抽**：这批 `company/` 文件的 frontmatter 带 **`faq:` 列表**（形如 `  - q: "问题？"` / `    a: "答案"`），**一条正则就能抽干净**（`re.findall(r'^\s*-\s*q:\s*["\'](.+?)["\']\s*$', t, re.M)`）；而**顶层那批文件没有 `faq:`**、问句散落在正文引号块与「面试官问：」行里，得走坑 72 的正文抽取。**判型顺序：先看 frontmatter 有没有 `faq:` → 有就抽 faq → 没有再抽正文**。**顺序反了会得到 0 条**（坑 92 的延续）。
> - 附带：**FAQ 的 `a` 字段本身就是答案要点**，可直接作为答案骨架的对照，但**它只是「一句话参考答案」，不足以支撑一道题的完整答案**——仍需回 L0 补机制细节。

> **坑 106（写「标注一致性」类题时，`p_e = 1` 的退化情形必须报「未定义」——把 0/0 写成 1.0 是把「没有信息」说成「完美一致」）**：2026-12-01 实测，写 Code Review Agent 的指标可信度题时发现：**Cohen's Kappa 的公式 `kappa = (p_o - p_e) / (1 - p_e)` 在 `p_e = 1` 时是 `0/0`，Kappa 在数学上未定义**——触发条件是「某个子集里标注者只用过一个类别」（例如分层报告时「全判没问题」的那部分）。**典型错误写法是 `kappa = pe === 1 ? 1 : ...`**，它会把这个子集报成「Kappa = 1.0，几乎完全一致」，而实际上**该子集根本没提供任何一致性信息**。
> - **正确做法**：函数返回 `{ value: number | null; po; pe; degenerate }`，**`p_e === 1` 时 `value` 返回 `null`**，分层报告里如实写「未定义」而不是填 1.0。
> - **第二个必须写进答案的边界：基率悖论**。正例稀疏时（Code Review 场景里大部分代码本来就没问题），**裸一致率 `p_o` 会高得离谱而 Kappa 接近 0**——2026-12-01 实测一组：100 条样本、1 条真有问题、两人仅在一处分歧，**`p_o = 0.97` 而 `kappa = -0.01`**。所以**只报裸一致率会得出「标注质量极好」的错误结论**，答题时必须点出这一层。
> - **配套**：这类题的 L0 取证走 **Crossref API** 核论文元数据（`https://api.crossref.org/works/10.1177/001316446002000104` → 直接拿到 title / author / container-title / 卷期页码），**比翻期刊站快且不会撞反爬**。

> **坑 107（候选考点里「用了某个统计量」的题，先用「构造一组数据把这个统计量跑出来」验证，再决定答案里写什么——本轮实测两次踩中）**：2026-12-01 写「Code Review Agent 指标可信度」与「工具选择漏斗」两题时，**两段示例代码都各有一个 bug，是靠实跑才暴露的**：
> - **Kappa 实现**：初版把 `p_e === 1` 直接返回 `1`，且**没意识到「基率悖论」要构造什么数据才能复现**——第一次构造的夹具（1 正例 + 9 负例、全部判对）**跑出来 Kappa = 1.0**，看起来「悖论不成立」，差点把这个结论删掉。**重新构造（100 条、1 条真阳性、标注者错标 2 条）才跑出 `p_o = 0.97` / `kappa = -0.01`** 的正确形态。**教训：写「某个效应会怎样」的断言前，先造一组「能触发该效应」的数据并把数字跑出来**，否则你验的是「我的夹具构对了吗」而不是「这个效应存在吗」。
> - **漏斗实现**：初版把「召回率」的分母写成了 `c.relevantTools.reduce(...)`，但 `c` 是**循环变量**——出了循环就是未定义，**TypeScript 编译期不报错、运行期才炸**；同时把「选型准确率」的分母写成了「候选集非空的任务数」，**把「没召回到」的任务也算进了分母**，会**人为拉低选型准确率、把锅甩给模型**（正确分母是「召回到相关工具的任务数」）；另外 `ceiling` 初版乘了任务层，变成 `r × p × a × t`（恒 ≤ 实际值，失去「上限」含义），应为 `r × p × a`。
> - **纪律**（与坑 81 / 84 / 103 同源，但这次是**统计量**不是业务逻辑）：**答案里出现的任何公式、比率、统计量，都要构造至少两组夹具实跑一遍**——一组「正常」、一组「触发边界/退化」，并把跑出来的数字直接写进答案正文。**lint / spec-audit / build 对统计量的语义零检查**。

> **坑 108（本仓库的「短 query 召回差」有官方口径可引，不必自拟判据——但两家的措辞不同，不能混写成一句）**：2026-12-01 写「短 query 与长 chunk 能否直接比较」时核到两个一手出处：
> - **E5**（`huggingface.co/intfloat/multilingual-e5-large`）模型卡原文：**"Each input text should start with \"query: \" or \"passage: \", even for non-English texts."**——论文为 **arXiv:2212.03533**（2022-12-07）。
> - **BGE 中文**（`huggingface.co/BAAI/bge-large-zh-v1.5`）模型卡把检索任务**显式命名**为 **`s2p`（short query to long passage）**，并写明 **s2p 任务建议用 `encode_queries()`（自动给每条 query 加指令「为这个句子生成表示以用于检索相关文章：」），corpus 侧用 `encode()` / `encode_corpus()`、不加指令**。
> - ⚠️ **两家措辞不同**：E5 是「**两侧都加前缀**」，BGE 是「**只在 query 侧加指令**」。**写成「检索模型都在 query 侧加前缀」是错的**；正确表述是「**两侧的输入约定必须按模型官方口径走，且主流检索模型普遍对 query 侧与 passage 侧做非对称处理**」。
> - 配套取证：**模型卡是这类「某个模型怎么用」的最省事一手来源**（`curl -sL "https://huggingface.co/<org>/<model>/raw/main/README.md" | grep -iE "query:|passage:|instruction"`），**不必去翻论文全文**。

> **坑 109（向量索引的「原子切换」有官方口径可引，但「墓碑 / 软删」是应用侧自建模式——两者必须分开写）**：2026-12-01 写「知识库更新后旧向量何时失效」时核到 **Milvus 官方 `Manage Aliases` 文档**（`milvus.io/docs/manage-aliases.md`；原始 md 在 `github.com/milvus-io/milvus-docs` 的 `site/en/userGuide/collections/manage-aliases.md`）：
> - 官方原文：alias 是 **collection 的「二级可变名字」**，作用是**把客户端与物理 collection 名解耦**，从而**不改应用代码即可在 collection 之间动态切换**；三步工作流 = **建新 collection → 灌数据并建索引 → 原子地把 alias 重新指向新 collection**，应用始终查同一个 alias 名、**零停机**，官方明确其用途含 **blue-green 部署**。官方还列出三条性质：**一个 collection 可有多个 alias / 一个 alias 同时只指向一个 collection / 请求先按名字找 collection，找不到再按 alias 解析**。
> - ⚠️ **「墓碑 / 软删」不是 Milvus 官方能力**：官方 `Delete Entities` 页给的是**按过滤条件或主键删除实体**（物理删除路径）。**墓碑（先写标记让读路径立刻不可见、存储侧异步回收）是应用侧自建模式**，答题时**必须区分这两者**，否则会把自家设计说成厂商特性。
> - 配套：**取 milvus 官方文档的快捷路径**——`milvus.io/docs/<page>.md` 这个 `.md` 后缀会返回纯文本（`manage-aliases.md` 返回 200 / 21KB），而**不带 `.md` 的 `/docs/manage-aliases` 返回 404**；若网页版是 JS 渲染取不到正文，就去 `milvus-io/milvus-docs` 仓里按 `site/en/...` 路径取原始 md。

> **坑 110（GitHub Pages 会间歇性返回 503，把懒加载 chunk 打成 Docusaurus errorBoundary——curl 校验全绿，但页面上的整块图不渲染）**：2026-12-01 实测：部署**完全成功**（`gh-pages` 已前进、Pages workflow `success`、`last-modified` 已更新、4 个新锚点全部 grep 命中、索引页 4 条也全命中），但浏览器打开 `/docs/ai/` 时「知识架构与认知演进全景图」标题下**整块空白**。诊断三步：
> - **DOM 侧**：`svg` 只有 10 个且**全是图标**、`pre` 为 0、`details` 为 0 → mermaid 根本没渲染；顺着 `h2` 找下一个兄弟元素，得到 `<div class="errorBoundaryFallback_UEDF"><p>Loading chunk 9794 failed. (error: .../assets/js/9794.45d5cbe7.js)</p><button>重试</button></div>`。
> - **network 侧**：该 chunk 请求 `status: 503`、`mimeType: text/html`、`failureReason: net::ERR_ABORTED`——**服务端返回了 HTML 错误页而不是 JS**。
> - **对照**：`curl` 同一个 chunk 是 200（302 字节）→ **间歇性**；reload 一次即恢复正常，mermaid 图正常渲染，4 个新节点文本全在 SVG 里。
> - **做法**：**不要重部署、不要重推**（产物没问题，重推只会再撞一次 503 窗口）；处置就是 **reload**，用户侧刷新页面即可。诊断顺序固定为 `query kind=network` 看 chunk 状态 → `run_script` 搜 `errorBoundaryFallback` → reload 复测。
> - ⚠️ **curl 校验查不出这类问题**：正文与索引是 **SSR** 的，HTML 里锚点都在；而 mermaid 图是**客户端渲染**的，**节点标题根本不进 HTML**（在懒加载 JS chunk 里）。→ **凡是本轮改动里含 mermaid 图，验收必须用浏览器实测渲染结果，不能只 grep HTML**；想在 HTML 里找节点标题是找不到的，要去 grep `assets/js/<chunk>.<hash>.js`。

> **坑 111（`gh-pages` 每次部署都是 orphan 单 commit，拿 git 历史做「上一版 vs 本版」对照是不可能的）**：2026-12-01 实测：`scripts/deploy.sh` 在 `build/` 目录里 `git init` 后 `git push -f ... HEAD:gh-pages` → **gh-pages 分支永远只有 1 个 commit**，每次部署覆盖历史。`git log --oneline -3 origin/gh-pages` 只有 1 条；`git fetch origin gh-pages --depth=50` 也只有 1 条（远端本身是浅历史）；`gh api repos/<o>/<r>/commits?sha=gh-pages&per_page=3` 同样只有 1 条。**推论：想确认「这次部署带没带新内容、是不是上一版的内容」，不能用 git 历史对照**。
> - **可用的替代对照法**：① **本地 build 产物 vs 线上 HTML 逐字节比**（`cmp build/docs/<x>/index.html <(curl -sL "<线上URL>?cb=$RANDOM")`，本轮两者**字节数完全相同**，即证明部署忠实）；② **chunk 文件名 hash 对照**（本地 `build/assets/js/<chunk>.<hash>.js` 的同名文件在线上存在且 hash 一致）；③ **`deployment-meta.json`**（在**站点根目录** `/web-interview/deployment-meta.json`，可直接 curl）里的 `sourceCommit` 对照 `origin/main` HEAD——这是最权威的「部署的是哪个 commit」。
> - **附带**：`deployment-meta.json` 是 `deploy.sh` 写的、**不在 git 仓库里**，别指望能在工作区找到它；要查就查线上。


> **坑 112（牛客搜索页的链接有两种形态并存，只抓 `/feed/main/detail/` 会漏掉一半结果）**：2026-12-02 实测：牛客搜索页的结果链接**同时存在两种形态**——`/feed/main/detail/<32 位 hex>?sourceSSR=search`（feed 帖，内容容器 `id="feed-dynamic-content-<id>"`，标题锚点 class `tw-cursor-pointer dy`）与 `/discuss/<15~25 位数字>?sourceSSR=search`（创作/文章帖，内容容器 `id="feed-post-content-<id>"`，标题锚点 class `tw-cursor-pointer po`）。**坑 63 记的「用 feed/main/detail 而不是 discuss」是「抓单个帖 URL」时的结论；搜索页的枚举两种都有。**
> - 实测反例：同一关键词下页面 `/feed/main/detail/` 出现 **0 次**、`/discuss/` 出现 **40 次**——只按前者抽会得到「0 条结果」的假象，而**页面体积正常（253KB）、标题正常（「…-搜索结果-牛客网」），不会被字节数门槛拦下**。
> - 修法：**按 id 集合判空，不按锚点 class 判空**——先 `re.findall(r'/feed/main/detail/([0-9a-f]{16,40})', t)` **加** `re.findall(r'/discuss/(\d{15,25})', t)` 去重，再**逐 id 就近取**（标题 = 含该 id 的第一个 `<a>` 的文本；预览 = `id="feed-(dynamic|post)-content-<id>"` 块内的 `class="placeholder-text"`）。
> - 附带：`/discuss/` 帖**抓正文**时仍应优先试 `feed/main/detail/<id>` 形式（坑 63）——**「搜索页怎么枚举」与「抓单帖用哪个 URL」是两件事**。

> **坑 113（`llm-master` 的 `faq:` 列表有两种引号形态，只按带引号抽会静默返回 0 条）**：2026-12-02 实测：坑 92 / 105 记的 frontmatter FAQ 格式是 `- q: "问题？"`（**带引号**），但 `company/` 目录里**有一批文件是不带引号**的：
> ```yaml
> faq:
>   - q: 用大模型做意图分类，就能算完整Agent吗？
>     a: 不一定。如果只是输入Query、输出类别，再进入预先定义的流程，更准确地说是分类器或路由节点。
> ```
> 只按 `^\s*-\s*q:\s*["\'](.+?)["\']\s*$` 抽，这批文件**返回 0 条**——而按坑 59 的纪律「0 命中要先打印前 30 行看格式」，打印出来**明明白白有 faq**，只是没有引号。
> - 修法：正则去掉引号强制，改为 `^\s*-\s*q:\s*(.+?)\s*$` 再**手工剥掉可能存在的首尾引号**。
> - **判型顺序不变**：先判 frontmatter 有没有 `faq:` → 有就抽 faq（**两种引号形态都要认**）→ 没有再按坑 72 抽正文。**判型对了但正则窄了，一样会静默返回 0 条**——坑 59 的「0 命中先打印原文」纪律在这里救了一次。

> **坑 114（`genai.owasp.org` 的风险条目 URL 带年份后缀，只有 LLM01 例外——按 `llm0N-<name>` 猜会 404）**：2026-12-02 实测：`https://genai.owasp.org/llmrisk/llm01-prompt-injection/` 能开，但 `llm02-sensitive-information-disclosure`、`llm06-excessive-agency`、`llm08-vector-and-embedding-weaknesses` 全部 **404**（**返回的 404 页体积也有 259KB，光看体积会误判**）。真实 slug 是：**LLM01 之外的条目都带年份**——`llm022025-sensitive-information-disclosure`、`llm032025-supply-chain`、`llm042025-data-and-model-poisoning`、`llm062025-excessive-agency`、`llm082025-vector-and-embedding-weaknesses`、`llm102025-unbounded-consumption`。
> - **取法不要猜**：从一个已知能开的页面里把全站链接抓出来再筛：
> ```bash
> curl -sL "https://genai.owasp.org/llmrisk/llm01-prompt-injection/" \
>   | grep -oE 'https://genai\.owasp\.org/llmrisk/[a-z0-9-]+/' | sort -u
> ```
> - 另一条更省事的通道：**OWASP 官方仓的原始 md**——`https://raw.githubusercontent.com/OWASP/www-project-top-10-for-large-language-model-applications/main/2_0_vulns/<文件名>.md`（文件名如 `LLM01_PromptInjection.md`、`LLM08_VectorAndEmbeddingWeaknesses.md`），**内容与站点一致但没有 JS 噪音**，取条目名与缓解清单用 raw 更稳。

> **坑 115（写「A 做法不如 B 做法」的示例时，夹具必须先验证两种实现结果不同，否则示例证明不了任何事）**：2026-12-02 实测：写「检索后过滤 vs 检索前过滤」的对比示例时，第一版夹具里**恰好只有 1 个块对当前用户可见**，于是两种实现**都返回同一条**——示例看起来跑通了，却**没有证明任何差异**，等于白写。改夹具（**6 个更高分的无权块 + 3 个有权块**）后差异才显现：topK 取 3 时后过滤 **0 条**、前过滤 **3 条**。
> - 纪律：**示例代码写完后，先跑一遍「两种实现的结果是否不同」**——不同才说明示例成立；相同就是**夹具没构出差异**（多半是可见项太少或分数分布没拉开）。这与坑 107 是同一条纪律的**对照版**：坑 107 是「造一组数据证明效应存在」，本条是「造一组数据证明两种做法有差别」。
> - 附带：**夹具里把「边界变量」也显式测一遍**（如无权限主体 → 空集、组授权 → 精确命中），否则示例只覆盖主干路径。

> **坑 116（mermaid v10+ 用 `foreignObject` 渲染节点标签，`svg text` 恒为 0——查文本会误判「图没渲染」；节点 ID 也不在可见文本里）**：2026-12-02 实测：在 `https://blog.zenheart.site/web-interview/docs/ai/` 上，全景图**其实渲染得完全正常**，但用最直观的查法全部报「没渲染」：
> - `document.querySelectorAll('svg text').length` → **0**
> - `document.querySelectorAll('text').length` → **0**
> - `document.body.innerText.includes('T3_36')` → **false**
> - **真实渲染形态**：节点标签是 `<foreignObject>` 里的 HTML div（本轮 143 个 `foreignObject` / 136 个 `g.node`）；节点 ID（如 `T3_36`）**从不出现在可见文本里**，只作为 `g.node` 的 `id` 属性，形如 `mermaid-svg-539429-flowchart-T3_36-68`。
> - **正确查法**（浏览器内 evaluate，坑 110 的续集）：
> ```js
> const svg = document.querySelector('.docusaurus-mermaid-container').querySelector('svg');
> // 节点 ID 走 id 属性
> Array.from(svg.querySelectorAll('g.node')).filter(n => (n.id || '').includes('T3_36'));
> // 标签文本走 foreignObject
> Array.from(svg.querySelectorAll('foreignObject'))
>   .map(f => (f.textContent || '').replace(/\s+/g, ' ').trim());
> ```
> - **与坑 110 的关系（重要）**：坑 110 是「**真没渲染**」（Pages 间歇 503 → chunk 加载失败 → errorBoundary），本坑是「**渲染了但查不到文本**」。两者症状相似、结论相反，**必须用「`g.node` 计数 + `foreignObject` 标签命中」双重判据区分**，**绝不能只凭 `svg text` 为 0 就判失败**——本轮就差点误判成「第二次部署把图打挂了」。
> - 附带：`document.body.innerText` 也**不含** `foreignObject` 里的标签（innerText 只取可见排版文本），所以「页面里搜不到节点 ID」**不能**作为未渲染的证据。

> **坑 117（官方指标文档的「展示名」与「源文件名」可以不是同一个词——按展示名去猜 URL 会 404）**：2026-12-03 实测：Ragas 官方指标索引里展示名是 **"Response Relevancy"**，但**源文件是 `answer_relevance.md`、正文小标题是 "Answer Relevancy"、代码类名是 `AnswerRelevancy`**——同一个指标三个名字。按展示名拼 URL（`/available_metrics/response_relevancy/`）**返回 404**（而 404 页体积高达 100KB，**只看体积会误判成「页面正常但没正文」**，坑 32/41 的同一类坑）。**正确取法：从索引页里把真实 href 抓出来**，或直接取 GitHub raw 的索引 md：
> ```bash
> curl -sL "https://raw.githubusercontent.com/vibrantlabsai/ragas/master/docs/concepts/metrics/available_metrics/index.md" | grep -nE "^\s*[-*] \["
> ```
> 该行会同时给出**展示名与文件名的对应关系**——这正是「同名不同路径」的证据来源。**教训**：引用官方指标名时，**展示名 / 文档小标题 / 代码 API 名三者要分别写清**，写进题里要注明「官方一名三物」，否则读者按任一个名字去搜都会困惑。
>
> **坑 118（算「累积 precision@k」时，用逐块计数还是累积计数，结果差一个量级——而且逐块计数会算得「更好看」）**：2026-12-03 实测：按 Ragas 官方公式 `Context Precision@K = Σ(Precision@k × v_k) / (top-K 中相关项总数)`，其中 `Precision@k = TP@k / (TP@k + FP@k)`，**TP@k / FP@k 是「截至第 k 位的累积计数」**。第一版实现**误用了逐块计数**（每个 chunk 单独判相关），结果 `[X,A]`（无关块在前）与 `[A,X]` 都得 **1.0000**——**排序信息被完全抹平**。改成累积计数后：`[A,X]` = 1.0、`[X,A]` = 0.5、`[X,Y,A,B]` = 0.4167，**排序敏感性才显现**。
> - **纪律**：实现任何官方排名类指标，**先把公式里每个计数量的「累积还是逐个」抄到注释里**，再写代码；**写完必须构造「同一集合、不同顺序」的对照组跑一遍**——若两种顺序得分相同，说明**你把排序信息丢了**（坑 115 的「两种实现结果不同才说明示例成立」在指标实现上的同款）。
> - 附带实测：**Context Recall 是纯集合运算，与顺序无关**（`[B,A]` 与 `[A,B]` 的 Recall 完全相同）；**当召回集合里全是相关块时，Precision 也恒为 1.0** → **两个指标都满分仍可能排序糟糕**，需要 NDCG / MRR 补位。**这是「只报 Precision + Recall」的盲区**，写题时要显式点出。
>
> **坑 119（官方文档站的「文档索引」比猜路径可靠，但索引页本身可能与实际 slug 不同构——两处都要看）**：2026-12-03 实测：`code.claude.com/llms.txt`（53KB）里每条索引项的**展示名与 URL 是分开的**——例如展示名 "Code Review" 对应 `code-review.md`，而 "Read and request reviews on a pull request" 对应 `code-review-pull-requests.md`（**同属 code review 主题却是两个不同文件**）。**只按主题词猜文件名会漏**：想把 severity 分级的原文找出来，必须先在 `llms.txt` 里 `grep -i "severity"`，定位到 `code-review-pull-requests.md` 这个具体文件，而不是只取 `code-review.md`。
> - **配套**：`code-review.md`（流程与四阶段）、`code-review-pull-requests.md`（severity 三档、check run 输出格式、severity counts JSON）、`approvals-github-rules.md`（谁必须批准、machine user 也算 person）**三个文件承载的是三组不同事实**——**一道题要引全三份时，索引里要分别列出**，不能笼统写「官方 Code Review 文档」。
> - **附带发现**（写题时的关键事实）：**官方 Code Review 的 check run 结论是 `neutral`，而 GitHub 把 `neutral` 与 `skipped` 都计为 passing** → **默认配置下 AI 审查拦不住任何合并**；且官方写明审查**只读 diff 与周边代码、不构建也不运行** → **发现不了运行期与并发期问题**；**零发现 ≠ 代码正确**（官方原话 *A review with no findings doesn't mean your code is error-free or secure*）。这三条是「AI 审查能否当合并门禁」这类题的 L0 骨架。

> **坑 120（牛客搜索页的「标题」在 DOM 里位于「内容容器」之前——按容器往后找标题，会把每个标题安到下一条帖子上）**：2026-12-04 实测：搜索页每个条目的 DOM 顺序是 **`href` → 标题 `<a class="tw-cursor-pointer dy|po">` → `<div id="feed-dynamic-content-<id>">` → 预览**（预览在容器内的 `<a class="feed-text">` 的 `placeholder-text` 里）。我最初写的解析器是「**从容器位置往后 6000 字符里找标题**」——**每条帖子的标题都被安到了下一条帖子上**（把「腾讯大模型算法岗一二面面经」当成了「小红书 Agent 研发 凉」，把「字节抖音电商 AI Agent 开发一面」当成了「启云方 AI Agent 秋招二面」）。
> - **后果**：① 写进题目的**延伸阅读链接描述与实际帖子不符**（公司名、轮次、问题出处全错）；② 选题时误判「这条 L2 出处来自哪家公司」，L0/L2 对账跟着错位。
> - **关键区分**：**预览文本在容器内部，所以「预览的归属是对的、标题的归属是错的」**——两者要分开验证，不要因为预览对上了就以为整条解析都对。
> - **修法（按 DOM 顺序配对，不要靠窗口猜测）**：把「标题 `<a class="tw-cursor-pointer (dy|po)">`」与「容器 `id="feed-(dynamic|post)-content-<id>"`」两个正则的**命中位置**一起收集、按位置排序，**标题在容器之前**，取「容器前最近的标题」；预览仍从容器之后的块里取。
> - **附带两条**：① **同一篇面经可能在搜索页出现两次、对应两个不同 id**（本轮 `c46b16d3177a…` 与 `ec4efb3494bc…` 的标题**都是**「腾讯大模型算法岗一二面面经」）——**按 id 去重时不能假设「一个 id 一篇帖」**；② 写完延伸阅读后，**必须直接抓那个帖 URL、核对 `<title>` 与你写的描述是否一致**（见坑 121 的验证手法）。
>
> **坑 121（探活牛客帖 URL 时边缘缓存会把「上一个请求的页面」返回给你，标题整体错位一格——用错位结果判链接有效性会得出相反结论）**：2026-12-04 实测：用 `curl` 逐个探 `/discuss/<id>` 与 `/feed/main/detail/<id>` 时，返回的 `<title>` **总是上一条请求的帖子的标题**——连续探 4 条得到「字节抖音电商 → 小红书 → 腾讯」这种明显错位的序列。**据此判断「某个 id 是不是有效链接」会把有效链接判成无效、把无效链接判成有效**（本轮一度把有效的 `c46b16…` 判成「页面找不到」、把已失效的 `discuss/<id>` 判成「200 有效」）。
> - **判据**：**加 cache-busting 查询串**（`?t=$(date +%s%N)`）与 `Cache-Control: no-cache` 重新抓，**标题稳定正确**才算数；必要时间隔 25 秒以上分次重抓。
> - **处置：以「站点自己生成的 href」为准**——从搜索页 HTML 里直接抓 `<a href="/(feed/main/detail|discuss)/<id>?sourceSSR=search">`，**这是站点给出的规范 URL，不要自己猜路径形态**；`/discuss/<id>` 与 `/feed/main/detail/<id>` **两种形态都要试**，且**形态因帖而异**（本轮「腾讯面经」是 feed 形态、「字节抖音电商」是 discuss 形态）。
> - **与坑 6/27/63 的分工**：坑 6/27 讲的是**频控导致骨架页**（判据是 `TITLE: 牛客网 - 找工作神器`）；坑 120/121 讲的是**解析与探活两个环节各自独立的错位**——前者是「内容没拿到」，后者是「拿到了但归属与身份是错的」，**两者不会同时表现为 404 或空页**，因此不能用同一套判据。
>
> **坑 122（Claude Code 官方 `plugins/plugin-evals.md` 提供了「改动有没有贡献」的一手口径，可直接用于「怎么证明这次改动有效」这类题）**：2026-12-04 实测：官方文档明确给出**双臂对照（with-arm / without-arm）**、**Δ = with 减 without**、**每用例默认跑三次取均值**、**只在 with-arm 才可能通过的 grader 必须在两臂都排除打分（否则虚增 Δ）**、**Δ 不改变退出码（门禁看绝对阈值）**、**CI 须同时 pin `--model` 与 `--judge-model`**、**`partial: true` 与被跳过付费 grader 的运行不得进趋势图**。这些是**官方原文**，写「效果归因 / 对照实验 / 消融」类题目时**不必自拟方法论**——直接引官方口径，比引二手博客的「做 A/B 测试」强得多。→ 配套：`code.claude.com/llms.txt` 里每条索引项的 URL 后缀换成 `.md` 就是该页 Markdown 原文（坑 75）。
>
> **坑 123（牛客搜索页的「预览」在作者把正文截断时会与正文对不上——题面取自预览时必须注明来源）**：2026-12-05 实测：京东 AI Agent 面经帖（`939625784929538048`）的 `content` 字段**只有 921 字符且停在「在 ReAct Agent 调用外部工具时，如果工具服」**（作者自己截断，坑 28 同款），而**搜索页预览里却出现了正文里没有的题面**（「你怎么做Agent的灰度发布？」）。两者**不是同一截断位置**——预览取的是 SSR 摘要字段，与 `content` 是两条独立的截断线。
> - **后果**：若按预览写题、又按 `content` 核对，会以为「预览里的题面是自己脑补的」而错误弃用；反之若只读 `content`，会漏掉预览里才有的题面。
> - **处置**：① 题面取自预览时，**在延伸阅读或出处里注明「题面取自搜索页预览」**；② `content` 与预览**任一存在**即可作为题面证据，不必强求全文；③ 两者都截断时，**换同题目的另一条出处**（同一场面试常有第二个 post id，见坑 89），不要猜补正文。
>
> **坑 124（牛客搜索页的差集要按「全部关键词的 id 并集」算，逐关键词报数会严重高估）**：2026-12-05 实测：13 组关键词（6 组主词 + 7 组扩展词）各返回 **90 个 distinct id**，但**两轮的 id 并集仍是 90**——第二轮 7 组关键词**一个新品都没带来**，全部与第一轮重叠。这不是采集失败，而是**搜索结果本身高度同质**：同一批热门面经帖在几乎任何 Agent 相关关键词下都排在前排。
> - **判据**：每轮抓完必须做**跨关键词的 id 集合比对**（不是只比字节数）：`new in round2 = B - A`；若为 0，说明**换关键词这条路已经走到头**，应转向别的通道（`llm-master` 的新目录、镜像里的 L2 仓、Hub 主站新分节），而不是继续加关键词。
> - **配套**：本轮实测**有效增量来自 `llm-master` 的 `company/` 子目录**（10 个文件，含淘天 / 美团 / 理想 / 百度 / 小红书 / 千问 RAG 的公司面经，其中 FAQ 型文件一条正则抽干净），而非搜索页——**这与坑 73「搜索页是首选通道」的结论需要并读**：搜索页仍是**发现**未开采帖最省力的通道，但**当它与其它通道重合时，增量就得从别处来**。
>
> **坑 125（`llm-master` 的 `company/` 子目录里，「FAQ 型」与「正文型」文件必须分别抽——判型顺序反了会静默返回 0 条）**：2026-12-05 实测：`company/` 下 10 个文件里，**6 个 frontmatter 带 `faq:` 列表**（一条正则抽 3~5 条带答案的问答），**另 4 个是正文型**（问句散落在正文，抽出的是 `### 标题` 这类**章节标题而非题面**，例如 `lm_spec_driven_development_interview.md` 用正文抽取法得到 **0 条**）。
> - **判型纪律（坑 92 / 105 / 113 的收敛版）**：**先看 frontmatter 有没有 `faq:` → 有就抽 faq（两种引号形态都要认）→ 没有再按坑 72 抽正文**。**判型对了但正则窄了，一样静默 0 条**（坑 113）；**正文型文件用 FAQ 正则抽同样是 0 条**——**两个方向都要防**。
> - **配套**：正文型文件抽出来的「`一、`/`###` 开头条目」是**概念条目**不是**面试题面**，不能直接当真题出处——它们更适合当**考点线索**，答案仍需回 L0 补。


> **坑 126（官方「金丝雀 / canary」章节可能不在你以为的站点根下——按子路径猜 URL 会 404，先从站内链接抓）**：2026-12-06 实测：Google SRE 的金丝雀发布章节**不在 `sre.google/sre-book/` 下**——`https://sre.google/sre-book/canarying-releases/` 返回 **404（1620 字节的 Google 错误页）**；而 `/sre-book/monitoring-distributed-systems/` 虽返回 200 / 73KB，**正文里 `canary` 出现 0 次**（它只是全书的目录页，章内容按小节拆到了别的 URL）。真正的章节在 **`https://sre.google/workbook/canarying-releases/`**（**SRE Workbook**，200 / 80KB，正文含金丝雀信号与对照信号可比、指标可归因、发现与回滚时间三段关键论述）。
> - **判据与修法**：**不要按「站点根 + 章节名」拼路径**；先 `curl` 站点上的一个已知页，再从它的 `href` 里把全站链接抓出来筛（本次是从 `release-engineering/` 的 TOC 里发现 `href="/workbook/canarying-releases/"`）。**「200 但正文 0 命中」和「404」是两种不同的失败**，前者尤其容易把人骗到隔壁目录页上。
> - **附带**：`sre.google/sre-book/` 与 `sre.google/workbook/` 是**两本不同的书**（Book = 原则，Workbook = 实践），金丝雀 / 发布工程这类**操作细节在 Workbook**。
>
> **坑 127（法律类 L0 的取全文路径：eur-lex 的 CELEX HTML 入口在本机返回 0 字节，改走镜像与全国人大官网）**：2026-12-06 实测：`https://eur-lex.europa.eu/legal-content/EN/TXT/HTML/?uri=CELEX:32016R0679` 与 `https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng` **均返回 0 字节 / 202 空响应**（反爬），而 **`https://gdpr-info.eu/art-17-gdpr/` 返回 200 / 89KB** 且含第 17 条完整正文。
> - **国内法规反而更好取**：**《个人信息保护法》第四十七条**在**全国人大官网**有权威全文——`http://www.npc.gov.cn/npc/c2/c30834/202108/t20210820_313088.html`（200 / 42KB），可直接 `grep` 出「**主动删除**」五类事由与「**删除个人信息从技术上难以实现的……停止除存储和采取必要的安全保护措施之外的处理**」这一句——**这句正是 AI 场景「权重删不掉」的合法落点**，比任何二手解读都硬。
> - **纪律**：写「某法规要求 X」类题目时，**必须取到法条原文并逐字引用关键句**，不要转述博客；取不到原文就**不录**（沿用坑 21 的 L3 只作线索纪律）。
>
> **坑 128（校准 / 统计类示例的夹具要让「最优解落在网格内部」——过度自信系数设太大，最优温度会顶到网格上界，看起来像算法失效其实是夹具失真）**：2026-12-06 实测：写「模型过度自信 → 温度缩放校准」示例时，第一版夹具用「高分段实际正确率只有 60%」的手工构造，**拟合出的最优温度是 T = 6.0（正好顶在网格上界）**、ECE 只从 0.4849 降到 0.2568——**看起来像温度缩放修不好过度自信**。改用「把真实 logit **乘以 2.5 倍**」的构造后，最优 T = **2.55**，**几乎精确复原了放大系数**，ECE 从 0.1554 降到 0.0139。
> - **纪律**：夹具参数**要让待求解的量在解空间内部**——**先验算答案的量级，再定夹具范围**；若拟合结果顶到网格边界（温度、lambda、正则系数这类），**先怀疑夹具而不是算法**，把网格放宽一档再跑（本次放宽到 0.25~8.0 后 T 落在 2.55）。
> - **配套断言**：校准类示例必须同时断三件事——① **ECE 显著下降**；② **排序不变**（温度缩放是严格单调变换，逐样本比对为 true）；③ **决策代价**（阈值 0.9 下误放行 31 → 1，**同时漏放行 158 → 275**）。**只报「校准后更准」而不报漏放行上升，就是把权衡藏起来了**（与坑 107、115 同源的纪律：示例要能证明权衡，不能只证明一边）。
>
> **坑 129（本轮「分布式锁租约过期仍会写错结果」这类看似全新的并发考点，多半已被既有题的「失败模式」一行覆盖——判定前先读既有题的结论段而不是只看题目标题）**：2026-12-06 实测：牛客 VIVO 一面问「多个 Agent 并行修改同一任务状态，为什么使用分布式锁仍然可能写入错误结果？锁租约可能在长时间推理或网络分区期间失效」——**全库 `分布式锁` / `fencing` / `栅栏令牌` 关键词 0 命中**，按坑 58 的口径本该判「真空白」。但打开 `{#p0-multi-agent-conflict-resolution}` 的**核心结论**才发现，它第三句已经写着「**分布式锁不是万能解**：锁粒度过大就退化成串行，**租约过期会脑裂**，时钟漂移会误判」，表格里也把「**租约过期脑裂**」列为悲观锁的失败模式。
> - **纪律**：**「关键词 0 命中」只是候选资格，不是结论**——**判定前必须打开既有题的结论段与对比表**，关键词可能藏在**一句话、一个表格单元格或「失败模式」这一列**里。坑 58 讲的是「grep 命中数只能当线索」，本条补的是「**grep 没命中也只是线索**」：两个方向的关键词都只是线索，**只有「是否存在同名独立题目 / 该考点是否已被完整论证」才是判定依据**（坑 62 的判定口径）。
> - **附带**：这与坑 74 的「另一个层 → 并入追问」是同一条纪律的两端——**同域 + 已被完整论证 = 不另立题**（本例既不另立题、也不必改写既有题，它已经写到位了）。

> **坑 130（`mianjing.json` 停更后，差集恒为空不代表「没有新帖」——新帖在牛客搜索页，而搜索页的「预览」已经够选出题）**：2026-12-07 实测：语料池 `mianjing.json` 最后修改停在 **2026-11-19**（416 条 / **16 个 distinct post id**，比上轮记录的 385 条 / 14 个 id 多 2 个 —— **语料池会隔一段时间才更新一次，但更新后 post id 数会变，不能沿用上轮的计数**）。本轮算差集：**16 个 id 全部已在台账** → 差集为空。**但同一周牛客上有大量新面经帖**。
> - **三条通道状态必须分别写（沿用坑 64）**：① 语料池差集 = 空（注明最后更新 2026-11-19）；② 镜像 L2 仓 = 无新增（`interview-question` 停 2025-09-07、`front-end-interview-handbook` 停 2026-10-05）；③ **站点搜索通道 = 本轮唯一有效来源**（4 组关键词 → **47 个 distinct post id**，其中**全部 47 个从未开采**）。
> - **关键收获：`llm-master` 的 `company/` 目录 10 个文件本轮全部重新抽了一遍，24 条独立问句里可用的只有 1~2 条**——绝大多数与既有题同族（短 query vs 长 chunk、知识库更新后旧向量失效、RAG vs Agent 自己 grep 等已在 `sources.md` 台账里开采过）。**这条通道已基本枯竭。**
>
> **坑 131（牛客搜索页的解析必须按 DOM 位置配对标题与容器——「标题在前、容器在后」，按窗口往后找标题会把每个标题安到下一条帖子上）**：2026-12-07 实测：沿用坑 120 的结论写解析器时，若把「标题 `<a class="tw-cursor-pointer dy|po">`」与「内容容器 `id="feed-(dynamic|post)-content-<id>"`」**分别收集命中位置再按位置排序**（取「容器前最近的同 id 标题」），解析正确率 100%；**若用「从容器位置往后 N 字符里找标题」**，47 条里标题与预览会**整体错位一格**。
> - **两条链接形态必须都枚举**（坑 112 的补充）：`/feed/main/detail/<hex>` 与 `/discuss/<数字>` 同时存在，**只抓前者会得到「0 条结果」的假象**（本轮实测某关键词下前者 0 次、后者 40 次，而页面体积正常、标题正常，不会被字节数门槛拦下）。**判空要按 id 集合判，不按锚点 class 判。**
> - 预览抽取的正确顺序（坑 76）：**剥 `<a>` 标签后再取 `placeholder-text`**，并把 `&nbsp;` 还原成空格。
>
> **坑 132（牛客频控会让「首次抓取拿到 185 字节正文、隔 75 秒重试仍是 185 字节」——但语料池里已经存有完整题面，不必为拿全文反复重试）**：2026-12-07 实测：两个未开采帖 `bed0467d…` / `87534100…` 首抓返回 **185 / 163 字节**（「未抽取到正文」），**隔 75 秒重试仍是 185 字节**（坑 89 说 70 秒以上可恢复，本轮未恢复）。
> - **但 `mianjing.json` 里已存有这两个帖的完整题面清单**（16 条 `q` 字段，含公司/轮次/角色）——**语料池不只有「post id 差集」这一个用途，它本身就是题面文本的可用来源**（坑 99：字段名是 `q` 不是 `question`）。
> - 处置：**选题靠语料池题面 + 搜索页预览；全文只对最终要引用的 1~2 个帖去抓，抓不到就用预览作出处并在延伸阅读里注明「题面取自搜索页预览」**（坑 123 的纪律）。
>
> **坑 133（出题时把 Markdown 标题写进 `<Answer>` 内部，`spec-audit` 会直接报 ERROR——追加题目的正确顺序是「标题 → 空行 → `<Answer>` → 正文」）**：2026-12-07 实测：把新题整段（含 `## 题目？ {#锚点}` 标题行）追加进 `<Answer>...</Answer>` 之间，`spec-audit.py` 报 `Answer#41 内出现 Markdown 标题: '##'`——**这会同时污染右侧 TOC**。
> - **正确结构**：`## 题目？ {#锚点}` 在 `<Answer>` **之外**，`<Answer>` 内只有正文与加粗区块标题（`**核心结论:**` 等）。
> - 追加题目的可靠姿势：**先写 `/tmp/qN.md`（不含标题行）→ 用脚本把「标题行 + 空行 + `<Answer>` + 文件内容 + `</Answer>`」整体追加到目标文件末尾**，不要手工拼 `<Answer>` 与正文。
> - 附带：`spec-audit` 的 ERROR 会让 `question-lint` 仍然通过（两者检查面不同），**所以门禁必须两个都跑**。

> **坑 134（PR 合并后的勘误分支会与 main 冲突，且 `update-branch` API 也解不开——正确做法是「从最新 main 开新分支 + 只取差异 + 推新分支名」）**：2026-12-07 实测：主批次 PR #68 squash 合并后（`main` 前进到 `560f41bc`），发现一处延伸阅读指向不准需勘误，于是把勘误提交到**原分支**并推上去 —— 但原分支的 base 是合并前的 `737d11c2`，**因此与已前进的 main 冲突**：
> - 裸 `git push` 报 **`! [rejected] ... (non-fast-forward)`**（本地从 main 重建的分支与远端旧历史分叉）；
> - **`gh api -X PUT repos/<o>/<r>/pulls/<n>/update-branch` 返回 `422 {"message":"merge conflict between base and head"}`** —— **GitHub 自己的「Update branch」按钮在真冲突时同样解不开**，别指望它。
> - **处置（不用 force、不删任何远端分支）**：① `git diff origin/main..<远端分支> -- <file> > /tmp/fix.patch` **只取差异**（本例是 1 行插入）；② `git checkout -b feature/<name>-fix origin/main` **从最新 main 开新分支**；③ `git apply /tmp/fix.patch` 应用差异；④ `git push origin HEAD:refs/heads/<new-branch>` **推到新分支名**；⑤ `gh pr close <冲突PR>`（附说明，**不删分支**）+ 用新分支 `gh pr create --head <new-branch>`。
> - **为什么不能 `git push --force`**：仓库约定**禁止 force push、禁止删任何远端分支**。旧分支（`feature/question-bank-refresh-20261207`）与新分支（`...-fix`）**都保留在远端**，历史一条不少。
> - **连带纪律**：**勘误合并后必须重跑一次部署**（否则线上仍是没有勘误链接的版本）—— 本轮因此多跑了一次 build + 部署 + Pages 构建等待，代价约 10 分钟，**这是必要的**。

> **坑 135（`mianjing.json` 的题面字段名是 `q` 不是 `question`——台账里「无题面」的旧结论可能只是读错了字段名）**：2026-12-08 实测：台账第 385 行把两个京东新增 post id 判为「这批新增记录的 `question` 字段为空，没有可用题面」——**这个结论是错的**。该 JSON 的题面字段名是 **`q`**（不是 `question`），实测 **416/416 条 `q` 全非空**，两个京东帖各含 **8 条真实题面**（京东物流 Agent 开发实习二面：RAG 拆分/存储/使用逻辑、Spring AI 框架结构、Agent 上下文、长期/中期/短期记忆、其他大模型调研；京东 AI 应用开发二面：AI 智能问答助手项目介绍、0→1 架构、LangChain4j 不足、MCP 与 Skill 区别、本地部署大模型及原因、本地部署 vs API 优缺点、多模态应用、物流/业务场景提效）。**16 条题面属可用素材，此前被误判为无题面。** → **做法**：读语料池前先 `python3 -c "import json;d=json.load(open('mianjing.json'));print(d[0].keys())"` **确认字段名**；台账里凡写「某 id 无题面」的结论，**都要回原始 JSON 复核一遍字段名**再采信。**这就是坑 99 警告的「静默少算」的复发实例**——读错字段名不会报错，只会安静地少出题。
> **坑 136（`anthropic.com/engineering/<slug>` 的 JS 空壳不是全站通病——同一目录下有的文章能取到正文，坑 78 的适用范围要收窄）**：2026-12-08 实测：坑 78 记的是「`anthropic.com/engineering/writing-tools-for-agents` 是 JS 渲染页，curl 只能拿到 79KB 空壳、正文取不到」。本轮实测**同目录下的另一篇** `https://www.anthropic.com/engineering/built-multi-agent-research-system` **正文完全可取**——curl 拿到 **212,779 字节**，剥标签后是 **68 行长文本**，包含「agents 约 4× chat token、多 Agent 约 15×」「token 用量单独解释 80% 方差」「任务价值要高到能覆盖增量成本」「共享同一上下文/依赖密集不适合」「orchestrator-worker」等**全部关键口径**。→ **做法**：**不要因为一篇文章取不到就判整站不可用**；判据应是「该 URL 的剥标签后文本行数与长度」——**空壳的特征是剥完几乎没有长文本行**，而不是「HTML 字节数小」（JS 渲染页的 HTML 反而可以很大）。**取工具设计最佳实践的正解是走 `platform.claude.com/docs/en/agents-and-tools/tool-use/define-tools.md`**（38734 字节，纯 markdown，正文完整），**它比 engineering 博客更适合当 L0 事实源**。
> **坑 137（既有题里与官方口径冲突的表述，要「就地限定」而不是整段重写——但 spec-audit 的 4000 字上限会逼你做取舍）**：2026-12-08 实测：既有 `{#p0-prompt-caching-kv-cache-optimization}` 写「一旦中间插入或删除了某轮对话，**该位置之后的所有 KV-Cache 缓存全部失效**」与「对命中 Prompt Cache 的 Token 给予 **50%~90% 的价格折扣**，首字延迟降低 **80% 以上**」。按 Anthropic 官方口径，**后半句无出处**（官方只给计费倍率：5 分钟 TTL 写入 1.25×、1 小时 TTL 写入 2×、读取 0.1×，另有部分模型 0.025× / 0.05× 例外；**没有统一的 TTFT 降幅百分比**），**前半句也要限定**（官方有 20-block 回看：**删除点之前写入的条目仍可命中**）。→ **做法**：**先读官方原文确定哪个数字要改**，再「就地改数字 + 加限定句 + 补可点击延伸阅读链接」，**不要重写整题**（重写会连带触发大量 WARN 噪声）。**但要注意 `spec-audit.py` 的正文上限是 4000 字**（去围栏代码、去空白后统计）——本轮三道新题初稿都在 4100~4530 字，**必须压缩到 4000 以内**，否则会引入基线里没有的新 WARN（坑 74 的「WARN 也要清零」口径）。**压缩的优先级：延伸阅读的描述文字 → 表格的列 → 「面试官视角」的加分项 → 核心结论的冗余修饰**，**不要删数字与官方引文**。

> **坑 138（GFM 表格单元格里，行内代码中的 `|` 会被当成单元格分隔符——`spec-audit` 查不出来，只有 build 才炸）**：2026-12-08 实测：在 `contributors/authoritative-sources.md` 的版本基线表里写 Dynamic Sampling 的约束式（形如「组内答对数严格介于 0 与 G 之间」的原文记法），`node scripts/question-lint.js` 与 `spec-audit.py` **全部绿灯**，但 `npm run build` 报 **MDX compilation failed**：`Unexpected end of file before name, expected a character that can start a name`，位置精确到 **line 151 column 557**。→ **根因**：GFM 表格解析**先按 `|` 切分单元格**，切分发生在行内代码解析**之前**，于是代码跨度里的竖线把一行切成两段，后半段的花括号落到代码跨度之外，MDX v3 把它当 JSX 表达式求值 → 报「expected a character that can start a name」。→ **做法**：① **表格单元格里的行内代码一律不写竖线**——把数学式改写成文字（「组内答对数严格介于 0 与 G 之间」），把 `|o_i|` 写成「响应长度 `o_i`」；② **`spec-audit.py` 查不出这类问题**（它只查 TOC / MDX 转义 / 模板占位符），**必须跑一次 `npm run build` 才算数**；③ 若确实要保留竖线，**写成转义竖线**再在代码跨度外补一句说明。→ **注意**：基线里已有的那条「集合基数之比」写法之所以能过，是因为切分后两段仍各自成对闭合——**这是巧合不是规律**，别拿它当先例。

> **坑 139（牛客帖的 URL 形态是「按帖而异」的，`feed/main/detail/` 与 `discuss/` 必须都试——而形态信息只存在于搜索页的 `href` 里）**：2026-12-09 实测：三个候选帖用 `https://www.nowcoder.com/feed/main/detail/<id>` 连抓 3 轮（每轮间隔 75 秒 + cache-busting 查询串），**返回的全是 911 字节骨架页**；换成 `https://www.nowcoder.com/discuss/<id>` 后**三个全部成功**——229KB / 293KB / 176KB，`<title>` 分别是「Agent 场景面试题与参考回答」「华为 - AI Infra / 大模型部署（一面）」「shopee Agent开发 一面」，`"content"` 字段长度分别为 12642 / 602 / 10194 字符。
> - **根因**：坑 63 记的「用 `feed/main/detail` 而不是 `discuss`」是**针对当时那一批帖**的观察，不是通则——**形态因帖而异**。坑 112 已经在枚举侧记过「搜索页两种形态并存」，但**抓取侧的对应结论被写反了**。
> - **正确取法（不要猜，用搜索页给的 href）**：解析搜索页时**把每个 id 的 `href` 一并存下来**（`href="/(feed/main/detail|discuss)/<id>?sourceSSR=search"`），抓取时**优先用搜索页给的形态**；拿不到 href 时**两种形态都试**。
> - **配合坑 121**：边缘缓存会把上一个请求的页面返回给你，**必须加 cache-busting 查询串**（`?t=$(date +%s%N)`）+ `Cache-Control: no-cache`，否则会拿到别的帖的正文而不报错。
> - **配套判据**：抓到 127KB~293KB 且 `<title>` 是**目标帖的标题**，才算成功；「体积正常但 `<title>` 是牛客首页标题」= **拿到的是首页/推荐流**，不是帖子页——此时 `"content"` 字段里是**站点公共区块的文案**（实测抽出来是「朋友要不考虑一下跨境电商大厂 SHEIN」这种推荐位），**不是正文**。
>
> **坑 140（`fetch-nowcoder.py` 只认 `feed/main/detail`，遇到 `discuss/` 形态的帖会一直返回骨架页）**：2026-12-09 实测：脚本对 `discuss/` 形态的帖连续 3 轮返回 681 字节、`TITLE: 牛客网 - 找工作神器`，而同一 id 的 `discuss` URL 用 `curl` 直接抓却能拿到完整正文。→ **结论**：**脚本的 URL 形态硬编码是本轮最大的时间黑洞**。**做法**：**先用 `curl` + cache-busting 确认形态与体积，再决定是否用脚本**；若要长期修脚本，应让它**按给定 URL 原样抓取并同时接受两种形态**，而不是内部改写路径。
> - **连带发现**：`curl` 抓到的 127KB 页面里，`"content"` 字段**出现多次**（实测 `contentComponent` 与 `content` 交替出现 20+ 组）——**第一个 `"content":"` 匹配到的可能是页面公共区块**，不是帖子正文。**必须先比对 `<title>` 与目标帖标题，再取 content**。
>
> **坑 141（权限闸门里「幂等键校验」必须前置于「额度扣减」，否则被拒的请求也会吃掉配额）**：2026-12-09 实测：写「工具调用的五道服务端闸门」示例时，把额度扣减（`bucket.tryConsume`）排在幂等键校验**之前**——**实跑立刻暴露**：一个**缺幂等键**的请求被拒时，配额**已经被扣掉**。若不改，一个反复重试的坏客户端可以**用无效请求把正常用户的配额耗光**（自己被拒，却让真正合法的调用失败）。→ **修法**：**幂等键属于「请求合法性」，额度属于「资源占用」**，前者必须先判；**顺序颠倒 = 一个拒绝路径变成了资源泄漏路径**。→ **配套纪律（与坑 81 / 103 / 107 同源）**：**凡是有「拒绝路径」的闸门代码，必须专门写一条「被拒请求不消耗配额」的用例**——只测「正常通过」与「被拒绝」两种结果，**测不出「被拒时消耗了多少资源」**。

> **坑 142（牛客详情页「体积正常但标题不对」= 拿到的是推荐流；多个 id 返回完全相同的字节数 = 缓存命中了同一页）**：2026-12-10 实测：用 `curl` 抓 `918802762677` 时，`feed/main/detail` 形态返回 **200 / 126,894 字节**，但 `<title>` 是「牛客网 - 找工作神器…」，`"content"` 字段抽出来是 **SHEIN 推广文案**——**这是站点公共区块，不是帖子正文，而且不报错**。更隐蔽的信号是：**连续抓几个不同 id 的 `feed/main/detail`，返回的字节数完全相同（实测三个 id 都是 126,960 字节）**——**字节数一模一样 = 边缘缓存把同一页返回给了所有请求**。→ **判据（两条都要过）**：① `<title>` 必须是**目标帖的标题**；② 体积要够（实测正文帖 170KB~325KB）。**只判体积会把推荐流当成功**（坑 140 已记 title 判据，本坑补充「字节数相同」这条更快的指纹）。→ **做法**：脚本里统一写成 `size > 100000 && !title.includes('找工作神器')` 才算成功，否则**换形态重试**（`discuss` 与 `feed/main/detail` 两种都要试，坑 139 / 140）；**「内容是别的帖」比「内容是空的」危险得多**——前者会让人把公共区块文案当成真题题面写进题库。

> **坑 143（判断「某条通道是否枯竭」要逐个文件名 grep 台账，不能只看目录规模）**：2026-12-10 实测：`llm-master` 的 `docs/interview/llm/` 顶层 29 个文件，台账里已记「顶层 29 个文件 + `company/` 子目录 10 个文件全部反复开采，本轮台账核查确认每个文件名都有命中记录 → 不再整体重扫」——**但本轮逐个文件名 grep 后发现 `ai_enhanced_development_openspec_superpowers_gstack.md` 的台账命中数是 0**，其余 28 个均有记录。**该文件的上一轮结论「每个文件名都有命中记录」是错的**（可能是上一轮只统计了子目录或按前缀匹配）。→ **做法**：判「某通道枯竭」必须**把该通道的文件名逐个列出来、在台账里 grep 计数**，把命中数为 0 的挑出来；**只看文件总数、只看子目录、或凭上一轮结论直接跳过，都会漏掉未开采文件**。→ **通用教训**：台账里的**汇总性结论（「已全部开采」「无新考点」）本身也是需要复核的断言**，不能直接当事实引用——这与「不凭记忆写版本号」是同一条纪律。

> **坑 144（对比型示例的夹具会让两种形态「无法区分」——指标选错 + 排布选错，断言当场失败）**：2026-12-10 实测：写「定时任务 vs 消息队列」示例时，第一版用 `maxWaitMs`（**单请求最大等待**）作对比指标，且把**慢任务排在队首**——于是**两种形态都等满 1000ms**，断言「MQ 形态最大等待更小」**当场失败**。→ **根因**：夹具让两种形态产生了**相同**的观测值，于是该指标**不携带区分信息**。→ **修法（三步）**：① **指标改成 makespan（全部任务完成所需时间）**——它对并发度敏感、对队首慢任务不敏感；② **把「慢任务排在队首」这种排布去掉或把两个论断拆成两组夹具**（无重启比 makespan、有重启比丢失量），**一个指标只能证一个论断**；③ **实跑是唯一能抓住这类失真的手段**（与坑 81 / 103 / 128 同源——那两次也是夹具失真被实跑拦下）。→ **纪律**：**每个示例的断言必须能指出「如果实现是错的，哪条断言会红」**；断言全绿但换不出差异，说明夹具没起作用。

> **坑 145（arXiv API 的短语检索会「看似命中、实则给错」，必须靠 `citation_title` 反查核 id）**：2026-12-10 实测：查「The Shape of CLIP」用 `ti:"Shape of CLIP"` 与 `all:"Shape of CLIP"` **两次都返回了无关论文**（`Gradient Shaping Beyond Clipping`、`High-Capacity and Low-PAPR BICM-OFDM…`），用 `ti:"Generalized Framework for the Embedding of Text and Images"` 则**返回 0 条**——**arXiv API 对多词短语的召回极差，且失败形态是「给了别的论文」而不是「给空」**。→ **做法**：① **先按作者 + 短词组合**（`au:"Gallo" AND abs:"modality gap" AND abs:"CLIP"`）缩小范围；② **拿到 id 后必须 fetch abs 页核对 `citation_title`**（这是坑 69 的加强版：**不仅 id 可能是错的，API 的检索结果本身也可能是错的**）；③ **记不住 id 的论文就不要写进题库**——本轮正因如此放弃了以「CLIP 模态鸿沟」为 L0 的那条候选路线，改用已核实的 `arXiv:2103.00020`（`citation_title` = "Learning Transferable Visual Models From Natural Language Supervision"，`citation_date` = 2021/02/26）。

> **坑 146（机构类站点不要按缩写猜域名——缩写撞域名会拿到完全不相干的站点，必须用「GitHub 组织 API + 页面标题」双验身份）**：2026-12-13 实测：查 "Agentic AI Foundation（AAIF）" 时按缩写拼域名，连踩三个坑——`aifoundation.dev` 返回 **200 / 19,911 字节**，但页面标题是「AI Foundation — Persistent Memory & Coordination for AI Agents」，是**另一个同名产品**（仓库 `QD25565/AI-Foundation`），与 AAIF 毫无关系；`aiaf.org` 返回 **200 / 71,779 字节**，实为**彩票站点**；`agentic-ai.foundation` 返回 **000**。真正的官网是 **`aaif.io`**（由 `web_search` 拿到，再经官方项目页与 GitHub 组织双向确认）。→ **做法三步**：① **不要按缩写拼域名**，机构站点优先用 `web_search` 拿官方 URL；② **用 GitHub API 核组织**——`https://api.github.com/orgs/<org>/repos?per_page=100` 能拿到真实仓清单与描述（`aaif` 组织下确有 `openresponses` 等项目），比猜域名可靠；③ **用页面 `<title>` + 正文首句核身份**——`aifoundation.dev` 体积正常且返回 200，**只判状态码与体积会误判**（与坑 32 / 41 / 142 同族：200 + 大体积 ≠ 内容正确）。→ **附带**：`web_search` 的命中结果里，**官方站点（`aaif.io/projects`）与官方仓（`github.com/aaif`）通常都在前几条**，用它们交叉确认比读二手解读更快。

> **坑 147（覆盖判定的「同名独立题目」口径要扩成「该考点是否在全库任何一处被完整论证」——考点常常写进别的题的正文小节，而不是独立成题）**：2026-12-13 实测：牛客题面「模型不直接调工具、而是写代码在沙箱里编排工具调用（Programmatic Tool Calling / Code Mode）」是个很扎实的考点，全库 grep「程序化工具」「Programmatic」只有 2 处命中。按坑 58 的口径（「是否存在**同名独立题目**」）会判成**未覆盖 → 该另立一题**。但打开 `04.protocols-ecosystem.md` 发现：**考点就写在 `{#p0-mcp-progressive-tool-discovery}` 的「原理解析」小节里，且是完整论证**（直调每次往返都要过模型、Code Mode 让模型写代码在沙箱执行、代价是客户端要实现沙箱、规范另有 "Combining Both Patterns" 一节）。**它不是独立题，但已被完整覆盖。** → **做法**：① 覆盖判定要问「**这个考点在全库任何一处，是否已经被完整论证过**」，而不是「有没有同名独立题」；② grep 命中后**必须打开命中处**，确认它是「标题行」还是「正文小节里的一个 bullet」；③ 若是正文小节，**再读它所属那道题的整段论述**——本例中它与「渐进式发现」共享同一条论证线（都在讲工具调用与上下文成本），另立一题必然争同一考点；④ **命中位置所在的锚点要一并记进台账**，否则下轮还会重复判一遍。

> **坑 148（二手文章里的精确数字默认不进题，除非能在官方仓 / 规范站核到——「核不到」就降级表述或直接弃用）**：2026-12-13 实测：写 Open Responses 那道题时，搜索结果里那篇第三方深度解读给出**大量极其具体**的数字与事实：规范「最新版本 2026-04-24」「首发 2026-01-15」「章程 2026-10-21 通过」「规范仓 commit `8907bc3`」「约 1.2K stars」「SDK 版本 openai 3.40.0 / 7.45.1」「七家厂商已实现」……**大部分准确，但也混着二手推断**。→ **做法**：① **能核的就去核**——本轮用 GitHub API 核到仓的 `created_at`（2026-01-15）、`license`（Apache-2.0）、`pushed_at`；用规范仓 `CHANGELOG.md` 核到两个带日期版本及其新增条目；用 `aaif.io/projects` 核到项目清单与十项目总数——**这三处 L0 一核，版本断言就站得住了，而且比二手解读更硬**（原文有 WebSocket 传输、`previous_response_id` 续接、60 分钟连接上限等具体条目）；② **核不到的直接弃用**——star 数、commit 哈希、SDK 版本号这类**会漂移的运行时数字**一律不进题，第二天就过期，写进题库等于给未来的自己埋雷；③ **通用纪律**：版本断言宁可写「官方仓 `CHANGELOG.md` 记为某日发布」，也不要抄二手文章里的「最新版本是 X」。

> **坑 149（`spec-audit.py` 的 WARN 基线 diff 要先把「文件路径」sed 掉再比，否则整份 diff 全是噪声、会被误读成「WARN 全变了」）**：2026-12-13 实测：坑 95 给的 diff 配方用 `grep -cE "Answer#"` 只比条数，而逐条比对时，基线文件在 `/tmp/base/...`、当前文件在 `docs/...`，**路径被写进 WARN 消息正文**（形如 `[docs/06.03.ai/05.runtime-internals.md] Answer#1 缺少…`），于是 `diff` 输出**每一行都显示为改动**，极易被当成「本轮引入大量新 WARN」而误判。→ **修法**：比对前把路径整段剥掉，只留 `Answer#N + 描述`：
> ```bash
> python3 skills/question-bank-refresh/scripts/spec-audit.py /tmp/base/docs/06.03.ai/$f 2>&1 | grep -oE "Answer#[0-9]+ .*" | sort > /tmp/b.txt
> python3 skills/question-bank-refresh/scripts/spec-audit.py docs/06.03.ai/$f 2>&1 | grep -oE "Answer#[0-9]+ .*" | sort > /tmp/c.txt
> diff /tmp/b.txt /tmp/c.txt && echo "WARN 集合与基线完全一致"
> ```
> 2026-12-13 按此法核对三个改动文件：WARN 集合与 `origin/main` 基线**逐条一致**（6 / 7 / 4 条），新增的三个题号**均未出现在 WARN 列表中**。

> **坑 150（断言要绑定「可观察的不变量」，不要绑定「抛错」这类运行时细节——`Object.freeze` 在 sloppy 模式的 CJS 模块里不抛错）**：2026-12-14 实测，写「运行级工具目录快照」这题时，断言 5 原写成「冻结对象被赋值时应抛错」，用 `try { (snap as any)['x'] = {...}; } catch { frozen = false; }` 判定。**实跑发现赋值既不抛错、也不改变值**——原因是 `node --experimental-strip-types` 跑 `.ts` 文件时按 **CommonJS** 加载，模块作用域**默认非严格**，而**严格模式之外给冻结对象赋值是静默失败**。于是那条断言无论实现对错都恒为真，**是个空断言**。→ **处置**：① 断言要写成**可观察的不变量**（「改写后 `resolveInRun(...).version` 仍等于旧值」+「`Object.isFrozen(obj)` 为真」），**不要写成「抛错」**；② 需要真正抛错时，**在代码里显式开严格模式**（`'use strict';` 或 `.mjs` / `package.json` 的 `"type": "module"`）；③ **反向验证不可省**——把期望值改错后进程应以**退出码 1** 失败，否则说明断言不携带区分信息（坑 115 的同款纪律在断言写法上的延伸）。
> - 与坑 81 / 103 / 107 / 144 同源：那几条管「夹具失真」，本条管「**断言写法失真**」——两者都会让「全绿」变成无效证据。

> **坑 151（协议给了「新鲜度提示 + 变更通知」不等于给了「快照语义」——出题前必须分清哪一层是规范保证、哪一层是应用自选）**：2026-12-14 实测，为「一次 Agent 运行内工具定义不漂移」这题找 L0 时发现 MCP 2026-07-28 的 `server/utilities/caching.mdx` 给了一整套「会变」的机制——`ttlMs`（新鲜度提示）、`cacheScope`（缓存作用域）、`notifications/tools/list_changed`（变更通知）、分页的「无跨页一致性保证」。**但规范从头到尾没有说「同一次运行应当看到同一份工具目录」**——它甚至明写 **「TTL 是 freshness hint, not a guarantee」**，且**需要完整快照的客户端 SHOULD 不带游标从头重取**。
> - → **「一次运行冻结一份工具快照」是应用层的自选纪律，不是协议保证**。写题时必须**把这个区分说在明面上**，否则读者会误以为规范背书了这个设计。
> - → **通用做法**：拿协议当 L0 时，先问一句「**这句话是规范说的，还是我从规范推导出来的？**」——MCP 这类「大量 SHOULD / MAY」的规范里，**推导出来的设计纪律比规范原文更危险**，因为它会随版本漂移。
> - → **取证入口**：`repos/specification/docs/specification/2026-07-28/server/utilities/caching.mdx`（四节：Cacheable Model / Interaction with Notifications / Interaction with Pagination / Security Considerations）+ 变更日志 Minor 第 5 条（SEP-2549）。**该文件在本轮之前全库 0 命中**——说明「规范里有一整个 utility 章节没人写过题」是真实存在的空白面，**找题时不要只扫 `server/` 顶层，`server/utilities/` 值得单独扫一遍**。
> **2026-12-14 复核补充（重要：新增一条「恢复路径」，省下未来一轮约 30 分钟）**：本轮 `gh-pages` 推送后，**首次由 push 触发的 legacy 构建约 13 分钟后 `errored: "Page build failed."`**（API 只给这一句，无日志）。**但用「不改内容也能触发构建」的 API 重触发同一个 commit，紧接着的那一次构建就 `built` 成功**——线上随即全部命中新锚点。
> - **处置顺序（本轮实测有效）**：① 先跑**排除项清单**（见下）确认不是自己的产物；② 排除项全过 → **不要**强推、删分支、改 `deploy.sh`、换构建机制；③ **直接 `gh api -X POST repos/<owner>/<repo>/pages/builds` 重触发**（返回 `{"status":"queued"}`），**同一 commit 无需重新 `deploy.sh`、无需重新 build**；④ 等一次构建周期后复查。
> - **本轮排除项实测结果（全部通过）**：**0 个符号链接**（mode 120000）、**0 个可执行位**（100755）、**645 个文件**、内容总体积 **89.2 MB**（对比上轮 81.8 MB，增量与新增内容 + `search-index.json` 由 19.7 MB 涨到 22.4 MB 相符）、最大文件 `search-index.json` 22.4 MB、**`.nojekyll` 在位**、**无大小写不敏感重名**、**无超长路径**、**远端 gh-pages clone 仅 19M 且很快**（排除「clone 变慢导致超时」）。
> - ⚠️ **仍建议做坑 66 的「决定性实验」**（推上一次已知可构建的旧产物再触发构建）——它才是**彻底**分开「内容问题」与「平台问题」的证据；**本轮没做该实验**（成本约一次完整 build + 一次 push + 一个构建周期），只用排除项清单把产物侧的可能性排到很低，结论仍属「强烈指向平台侧」而非「已证明平台侧」。
> - **GitHub Status 面板显示 Pages `operational` 也不构成反证**——大面板只报大故障，覆盖不到这类退化（本轮再次验证：Pages operational，同时构建连续 errored）。
> - **站点内容的安全边界（重要）**：若本轮改动**只在 `skills/` 与 `contributors/`**（不在 Docusaurus 站点构建范围内），则**再次部署即使 Pages 构建失败，也不会影响线上已发布的内容**（构建失败时 Pages 保留上一版已发布内容）——**所以「补台账 → 再部署」是低风险动作**；但若改动落在 `docs/`，则构建失败期间线上会停留在旧版本，需按上面的顺序重触发。
> **坑 152（GFM 表格行里多出来的一个管道，会把「最后一列」静默丢弃——lint / spec-audit / build 三道门禁全查不出来，要用「GitHub markdown API」当渲染裁判）**：2026-12-14 实测，`skills/question-bank-refresh/references/sources.md` 的**已知缺口表**有 **73 个数据行**，其中 **11 行多了一个管道**（`| 缺口 | 影响 | 应对 |` 是 3 列，这些行却有 **4 个单元格**）——**多出来的那个单元格正好是「应对」列的内容**（`不用录` / `不录`）。
> - **GFM 的行为（规范原文）**：「The remainder of the table's rows may vary in the number of cells. If a row has fewer cells than the header row, empty cells are inserted. **If a row has more, the excess is ignored.**」→ **超出的第 4 格被直接丢掉**，于是这些行在 GitHub 上的「应对」列**是空的**，内容沉到了被忽略的格子里。**页面能正常渲染、看不出报错，但内容没了。**
> - **三道门禁为什么全绿**：① `question-lint.js` 只查锚点与重复 slug；② `spec-audit.py` 查 TOC 纯净度 / MDX 转义 / 模板占位符 / 字数；③ `npm run build` 只管 `docs/` 下的 MDX——**`skills/` 不进站点构建**（坑 26），所以构建不可能发现它。⚠️ **`contributors/` 是进构建的**（坑 153 更正），那里的表格 bug **线上用户可见**。
> - **可靠的判据（不是「数管道」，而是「问渲染器」）**：**用 GitHub 自己的 markdown 渲染器当裁判**，数输出的 `<td>` 个数：
>   ```bash
>   python3 - <<'PY' > /tmp/md.json
>   import json
>   from pathlib import Path
>   lines=Path("skills/question-bank-refresh/references/sources.md").read_text(encoding="utf-8").split("\n")
>   print(json.dumps({"text":"\n".join([lines[88], lines[89], lines[152]]), "mode":"gfm"}))
>   PY
>   gh api markdown --input /tmp/md.json | grep -oE "<td[^>]*>" | wc -l    # 期望 = 数据行数 × 表头列数
>   ```
>   **修法**：把「影响」列被误拆开的那一根管道删掉（**合并两段文字时补一个分号，别留下悬空的句子**），让每行回到 **表头列数** 个单元格。2026-12-14 实测：修前 1 行数据 → 渲染出 3 个 `<td>`（应对列消失）；修后 → 渲染出 3 个 `<td>` 且第 3 格就是「不用录」。
> - **与坑 102 / 138 的关系**：坑 102 是「**表中间插空行**会让表格整个截断」；坑 138 是「**行内代码里的 `|`** 会被当成单元格分隔符」；本条是「**作者手多打了一根管道**，把一列挤成两列、最后一列被 GFM 忽略」。三者症状不同、判据也不同：**前两者看源码能看出来，本条必须看渲染结果**。
> - **通用纪律**：任何多列 Markdown 表，**改完都要用渲染器数一遍 `<td>`**——「源码看起来像对的」和「渲染出来是对的」是两件事。

> **坑 153（`contributors/` 目录**是站点构建的一部分**——坑 152 里「`skills/` 与 `contributors/` 根本不进站点构建」这句对 `contributors/` 是错的；且行内代码里的 `|` 在这里会**静默丢列**而不是让 build 炸）**：2026-12-15 实测（同时更正前文）：
> - **更正前文**：`docusaurus.config.ts` 第 92–100 行有第二个 docs 插件 `id: 'contributors'` / `path: 'contributors'` / `routeBasePath: 'contributors'`，第 39 行的 `docsRouteBasePath` 也含 `'/contributors'`。→ **`contributors/authoritative-sources.md` 会渲染成线上真实页面**（`/contributors/authoritative-sources/`），**那里的表格 bug 是线上用户可见的**，不是内部文档瑕疵；坑 26 的原话「`skills/` 下的改动不进站点构建」仍然成立。
> - **坑 138 的另一半（此前没记录）**：坑 138 说行内代码里的 `|` 会让 `npm run build` 报 MDX 编译失败——**那只是碎片恰好含 MDX 非法语法（如 `{...}` 花括号）时的表现**。2026-12-15 实测另一个实例：`contributors/authoritative-sources.md` 里「RAG 检索侧指标口径」那行，公式写成行内代码 `` `|召回的相关上下文数| / |参考上下文总数|` ``——**4 个竖线把一行切成 9 段**，表头只有 4 列 → GFM「超出列数即忽略」→ **`question-lint` 绿、`spec-audit` 绿、`npm run build` 绿**（碎片里没有花括号，MDX 解析得了），**但线上该行的「常见错误写法」与「核对入口」两列是空的**，第 2/3 格只剩「公式 `」「召回的相关上下文数」「/」这类碎片。→ **同一个根因有三种表现：炸 build（坑 138）、静默丢列（坑 152）、静默错位（本条），判据统一是「问渲染器」。**
> - **判据（坑 152 的那套，两处复用）**：① 用 GitHub markdown API 当裁判（`gh api markdown --input` + 数 `<td>`）；② **或者直接数构建产物里的 `<td>`**——后者能顺带验证真实渲染效果，且不用联网：`python3 -c "import re;h=open('build/contributors/authoritative-sources/index.html',encoding='utf-8').read();…" `。2026-12-15 实测：修前该表 116 行里目标行的 4 个 `<td>` **内容是错位碎片**（第 4 格内容整个消失）；修后 **118 行全部是 4 列、目标行四格内容完全正确**。
> - **修法**：**表格单元格的行内代码里一律不写竖线**——除法写成「÷」或「除以」；确实要保留就写成 `\|` 并在代码跨度外补一句说明。

> **坑 154（Node 的 `console.assert` 失败时**不会**让进程以非零退出码结束——用它做夹具断言，「全绿」就是无效证据）**：2026-12-15 实测：本轮 4 道题的代码示例第一版都用 `console.assert(...)` 判失败，**跑出来退出码全是 0**，看着像「全绿」，**但断言其实是失败的**——`console.assert` 只往 stderr 打一行 `Assertion failed`，**不抛异常、不改退出码**。→ **处置**：① 夹具里**自己写 `assert(cond, msg)`，失败时 `throw new Error(msg)`，或 `console.error(msg); process.exit(1)`**；② 门禁脚本判断「夹具通过」**必须看退出码**，不要只看 stdout/stderr 有没有 `Assertion failed`；③ 这与坑 150 / 坑 115 是同一条纪律的两个侧面——**断言既要绑定「可观察的不变量」，也要真的能让进程变红**。

> **坑 155（用 heredoc 把中文脚本喂给 `python3 -` 会直接 `SyntaxError: Non-UTF-8 code`——中文脚本一律先落盘再执行）**：2026-12-15 实测：`python3 - <<'PY' … PY` 的脚本正文只要含中文，Python 读 stdin 时会按源码文件的方式按行解码，**遇到非 UTF-8 字节就报 `SyntaxError: Non-UTF-8 code starting with '\xe6'`**（`\xe6` 是中文 UTF-8 首字节）——**整段脚本一行都跑不了**。→ **处置**：**用编辑器 / `write` 工具把脚本写成文件再 `python3 /tmp/xxx.py`**，不要用 heredoc 传中文。→ **与坑 33 / 坑 101 的区别**：那两条是 `cat >> file <<'EOF'` / 脚本**写中文文件**时**静默写坏**（变成 U+FFFD，必须靠扫描才能发现）；**本条是硬报错、一眼看见**。**症状不同、判据不同，但根因同源：中文 + shell 管道。**

> **坑 157（牛客详情页有 40 个 `"content"` 字段——「取最长的那个」会拿到**别的帖子的正文**，本帖正文在 `prefetchData[*].ssrCommonData.contentData`）**：2026-12-16 实测，本轮抓 9 个牛客帖时，**`fetch-nowcoder-posts.py` 的 `content_of()` 取「最长的 `content` 字段」连续两次取错**，而且错得极隐蔽：
> - **错例 A**：`962058256526946304`（《AI 应用面试还是绕回后端了》，讲快手 AI 岗面试 Redis 大 key / 热 key）——脚本取到的是**页面上 `similarRecommend[4].momentData`，即一篇 2022 年的无关帖**（「兄弟们，我第二次被同学告密了」，正文里的图片路径是 `images/20220815/`）。**若照此出题，题面会来自一篇完全不相干的帖子。**
> - **错例 B**：`9885ed76dc5f46b0aee12f98cb2ea8aa`（《蔚森智能 AI应用开发面试》）——本帖正文只有 **1134** 字符，而推荐位那篇《Agent 面试别再只背 ReAct 了》有 **2649** 字符，脚本取了后者。**「本帖正文更长」与「本帖正文是最长」完全无关。**
> - → **根因**：牛客详情页的 SSR 状态里，`content` 字段**有 40~49 个**：`prefetchData[*].ssrCommonData.contentData`（**本帖**）＋ `similarRecommend[i].momentData`（**相关推荐的其它帖子的正文**）＋ 热榜条目的正文。**取最长 = 取到推荐位**。
> - → **正确入口（本轮已落地到两个脚本）**：解析 `window.__INITIAL_STATE__` → 取 `prefetchData[*].ssrCommonData.contentData`，并用**其 `title` 与页面 `<title>`（去掉「_牛客网」）相等**来锁定本帖；`prefetchData` 顶层 key 是字符串 `"1"` / `"2"`（且 `prefetchData["1"]` 可能是**字符串**而不是对象，遍历前要先判 `isinstance`）。
> - → **边界 1（正文被删）**：`contentData` 存在但 `content` 为空 ⇒ 帖子**已删除 / 不可见**（`contentData.showMessage.message` 是「内容不存在」）。此时**必须返回空串**，绝不能退回「取全页最长的字段」——那又会把推荐帖当正文。
> - → **边界 2（通用壳页）**：`/feed/main/detail/<id>` 对**多数 id 返回同一个壳页**（title 是「牛客网 - 找工作神器…」，各 id 的 `contentData` 完全相同）；**但对部分 id 它反而是唯一能拿到正文的那一形态**（本轮 `67320f7a…` 的 discuss 形态是壳页、feed 形态才有 3382 字符正文）。→ **两种形态都要试，且判定必须靠 title，不能靠体积**（见坑 158）。
> - → **自检口径**：抓到正文后，**必须与「搜索页预览」对一句**——预览取自 SSR 摘要，与 `content` 是两条独立的截断线（坑 123），但**主题必须对得上**；对不上就是取错了字段。本轮正是靠「预览讲快手 Redis / 正文讲代课」这个反差定位到 bug 的。
>
> **坑 158（牛客「通用壳页」的体积也有 124647 字符——`size > 100000` 这道门槛拦不住它，只能靠 title 判）**：2026-12-16 实测，`/feed/main/detail/<id>` 返回的壳页字符数是 **124647**（各 id **完全相同**），远大于 `fetch-nowcoder-posts.py` 里的 `size > 100000` 门槛——**门槛形同虚设，唯一有效的防线是 title 里有没有「找工作神器」**。→ **修正**：判定改成「`size > 100000` **且** title 不含「找工作神器」**且** `content_len > 0`」三项同时成立；**`content_len == 0` 要当作失败**（它同时覆盖了「正文被删」与「抓到的是壳页」两种情况）。另附一条**判空纪律**：**不要拿「这个 id 的 content_len 是 0」去推断「这个帖没价值」**——本轮 `959049834269282304` 与 `67320f7a…` 都是**形态选错**，换个形态就有正文。
>
> **坑 159（数 Markdown 表格的单元格时必须按 GFM 转义规则切分——`\|` 不是分隔符，否则会把「已正确转义的竖线」误判成丢列 bug）**：2026-12-16 实测，给 `contributors/authoritative-sources.md` 的版本基线表加一行后，用 `line.split("|")[1:-1]` 数单元格，发现「向量索引结构」行有 **5 个单元格**（表头只有 4 列），一度以为是坑 152 同款的丢列 bug。→ **真相**：该行正文里有一个**已正确转义的竖线** `\|`（原文是 NeurIPS 条目标题 `"Rand\|NSG: Fast Accurate…"`），GFM 规定 `\|` 渲染成字面竖线、**不切分单元格**；用 `gh api markdown` 实测该行渲染为 **4 个 `<td>`、竖线原样出现**，`th=5 / td=16` 与期望完全一致——**页面本来就没有 bug，是计数方法错了**。→ **两条纪律**：① 数单元格要用**转义感知**的切分 `re.split(r'(?<!\\)\|', line)[1:-1]`；② **最终判据永远是渲染器**（`gh api markdown --input` 数 `<td>`，坑 152/153 的那套），**不要因为「源码里数出来多一个管道」就直接去改正文**——把一个本来正确的 `\|` 删掉，反而会把标题改错。
>
> **坑 160（本机 Python 3.9 读源码：单行 UTF-8 超过 1024 字节就报假的「Non-UTF-8 code」错——与坑 155 报错文本几乎一样，修法却完全不同）**：2026-12-17 实测，写一个把三行**长中文表格行**塞进 `new_rows` 列表的 Python 脚本，`python3 xxx.py` 直接报 `SyntaxError: Non-UTF-8 code starting with '\xe9' in file xxx.py on line 8, but no encoding declared`。
> - **报错位置是假的**：那一行的字节完全合法。**一步区分**：`file xxx.py` 说 UTF-8、`open(..., encoding='utf-8').read()` 无异常、`ast.parse()` 通过，但 `python3 xxx.py` 报编码错 → **就是这条坑**。
> - **阈值精确到 1024 字节**：实测单行 **990 字节 OK / 1020 字节 FAIL**；而**纯 ASCII 的 3000 字节行正常** → **限制是「单行字节长度 × 含非 ASCII」，与文件总长无关**（也别怪文件编码声明）。
> - **修法**：**把长中文文本放进数据文件（`.txt` / `.json` / `.md`），Python 脚本只负责读文件**；或把长行拆成多个短字符串拼接（每行 < 1024 字节）。**加 `# -*- coding: utf-8 -*-` 无效**（实测）。
> - **与坑 155 的分工**：坑 155 是「heredoc 把中文脚本喂给 `python3 -` → 硬报错」，修法是**先落盘再执行**；本条是「脚本文件本身有超长行 → 同样报错的另一种成因」，修法是**改行长度**。**两者报错文本几乎一样，别搞混**。
> - **连带纪律**：用 `write` 工具生成含长中文的脚本时，**直接改用「数据文件 + 短脚本」的结构**，不要把长表格行写进 `.py`。
>
> **坑 161（新采到的口径与既有题冲突时，先分清「冲突的是结论还是适用条件」——多半只要给旧题加前提条件，不必重写也不必另立题）**：2026-12-17 实测，既有 `{#p0-ai-stream-markdown-flicker}` 无条件教「未闭合代码围栏先投机补齐（Speculative Closure）」，而本轮采到的一线面经明确说「**如果模型中途断流，需要在 UI 中显示未完成状态，不能自动补全成正常代码并误导用户**」——**两者看起来直接矛盾**。
> - **处置不是「删掉投机补齐」也不是「另立一题」**，而是**给既有题加前提条件**：「这条规则**只在流仍存活期间成立**；流以未完成 / 失败终态结束时**必须撤回补齐**并把该段标成未完成」，并在既有题里指向新题锚点（`{#p1-streaming-terminal-state-incomplete-vs-complete}`）。
> - **通用判据**：新口径与既有题冲突时先问「**冲突的是结论本身，还是结论的适用条件？**」——**冲突的是适用条件**（既有结论在更严的前置条件下依然成立）→ **就地限定**（坑 137 的精神）；**冲突的是结论本身** → 才需要重写或开勘误分支。
> - **连带纪律**：给既有题加限定后**必须重量正文长度**（坑 85 / 97 的 4000 字闸门），并按坑 95 / 149 与 `origin/main` 基线做 WARN 集合 diff——本轮那题加限定后仍在阈值内、基线 WARN 集合逐条一致。
> - **本轮产出**：这条修法一次同时满足了「不推翻既有题」与「不放过与新证据冲突的旧表述」两个要求，是**增量刷新里性价比最高的改动类型**——比新增一道题更能把题库纠偏。
>
> **坑 162（GFM 表格的「分隔行」有两类塌陷——① 根本没有分隔行 ② 分隔行的单元格数 ≠ 表头行的单元格数——**两者都会让**整张表**塌成裸管道段落，而 `question-lint` / `spec-audit` / `npm run build` 三道门禁全绿）**：2026-12-17 实测，新写的 `scripts/table-lint.py` 扫全站构建产物，查出 **6 个页面、10 处塌陷表格**（详见 `references/sources.md` 同日记录）：
> - **类型 ②（分隔行列数不符）**：`docs/03.css/03.value.md` 的 `display:none` 对照表，表头 `| 分类|display: none|visibility: hidden|` 是 **3 列**，分隔行 `| --- | --- | --- | --- |` 却是 **4 列**。
> - **类型 ①（完全没有分隔行）**：`docs/06.01.engineering/07.security.md` 的 5 张表、`docs/02.html/00.concept.md`、`docs/02.html/03.ui-event.md`、`docs/05.02.vue/02.01.component.md`、`docs/11.paradigm/01.oop.md` 各 1 张——**表头行下面直接就是数据行**。
> - **GFM 规则（用 `gh api markdown` 与仓库自带的 `remark-parse` + `remark-gfm` 双路对照实测）**：表格 = 表头行 + 分隔行 + 数据行，**分隔行的单元格数必须与表头行相等**；**分隔行缺失**同样让整表不被识别。两种情形的表现都是**整表塌成一段带竖线的普通段落**。
> - **与既有坑的关系（这是第四类，别和前三类混）**：坑 102 是「表中间插一个空行 → 表格被截断成两段」；坑 138 是「行内代码里的 `|` 让 MDX 编译炸掉」；坑 152 / 153 是「行内多打一个管道 → **只丢最后一列**」；坑 159 是「数单元格时没按 `\|` 转义规则切分 → 计数方法错」。**本条是「分隔行自身的结构不对」→ 整表塌陷**，判据是「**表头列数 vs 分隔行列数**」。
> - **两个容易踩的计数细节**：
>   - **GFM 的前导 / 行尾竖线是可选的**：`| a | b |` 与 `a | b` 都是 **2 列**，分隔行 `---|---|` 是合法的 **3 列**分隔行。→ 数单元格时**必须先剥掉可选的前导竖线**（只按 `line.startswith('|')` 判断，会把 ` --------- | --- |` 这种「前导空格 + 竖线」的行数错，进而把好表误判成坏表——本轮就踩到过，一度误报 28 处）。
>   - **塌陷后的段落不一定以 `|` 开头**：表格首行不带前导竖线时（如 `场景 | 实现说明`），塌出来的是 `<p>场景 | 实现说明\nAngular | ...</p>`——**只 grep `<p>|` 会整类漏掉**。→ 判据要用「**段落里有 ≥2 行像表格行**」。
> - **纪律**：**上线前先跑 `python3 skills/question-bank-refresh/scripts/table-lint.py`**（build 模式扫 `build/**/*.html`，**零误报**），需要定位源码行号时再加 `--source`。

> **坑 163（牛客多 id 可以一次性批量抓——本轮 5/5 命中、零频控，比逐个抓省一半时间，且可整体交给子代理跑）**：2026-12-18 实测，`fetch-nowcoder-posts.py` 接**一个 JSON 数组**（5 个 id）一次跑完，**5 个帖全部 http=200 且标题均不含「找工作神器」**——**没有触发频控，也没有一次重试**。
> - **用法**：`python3 skills/question-bank-refresh/scripts/fetch-nowcoder-posts.py '["<id1>","<id2>",...]'`（注意是 **JSON 数组字符串**，不是空格分隔的多个参数）。
> - **形态分布是随机的**：同一批里 `feed/main/detail` 命中 2 个、`discuss` 命中 3 个——**脚本会两种形态都试**（坑 157），所以**不必自己指定形态**。
> - **归属校验（关键，别只信脚本）**：页内 `prefetchData[*].ssrCommonData.contentData` 里会混进 `similarRecommend` **推荐帖**的正文。必须逐帖校验**被选中的 `contentData.title` 与页面 `<title>`（去掉「_牛客网」）逐字相等**——相等才说明抓到的是本帖正文（坑 157 的正解）。
> - **可整体委派**：抓取 + 逐帖定向 grep 是**纯读取**任务，**适合交给子代理**并行跑（本轮即如此），主会话只收「题面 + 上下文 + 岗位线索」的结论，不吃整页 HTML 的上下文。
> - **与坑 6 / 27 的关系**：坑 6 说「连抓会频控」，本条是它的**补充**——**批量一次抓 5 个不一定频控，逐个串行抓反而更容易把窗口打满**。若批量抓出现骨架页，等 1~2 分钟再整批重试。

> **坑 164（凭记忆写 arXiv 编号是最容易犯、也最容易被 2 秒命令否掉的错误——`curl arxiv.org/abs/<id>` 一条 grep 就能验）**：2026-12-18 实测，本轮差点把 **Late Chunking** 写成 `arXiv:2403.04671`；实际拉下来发现该编号是另一篇毫不相关的论文《Greater than the sum of its parts: The role of minority and majority status in collaborative problem-solving communication》（Cavazos & Nixon，**2024/03/07**）。**正确编号是 `arXiv:2409.04701`**（Günther / Mohr / Williams / Wang / Xiao，**2024-09-07**）。
> - **一键核验法**（比 `web_fetch` 省上下文，坑 23）：
>   ```bash
>   curl -sL --max-time 25 "https://arxiv.org/abs/<id>" | grep -oE 'citation_title" content="[^"]*"|citation_date" content="[^"]*"'
>   ```
>   返回的 `citation_title` 与你写的论文标题对不上 → **编号记错了，立刻停**。
> - **纪律**：**任何 arXiv 编号在写进题库前必须跑这一条**；编号错的题库里答案会指向完全无关的论文，比版本号写错更隐蔽（读者顺着链接点过去发现讲的是别的事，题面却言之凿凿）。
> - **与坑 22 的关系**：坑 22 讲的是「论文级断言要回原文核对年份」，本条给出**可复制的具体命令**——把「要核对」变成「一条 grep」，就不容易跳过。

> **坑 165（macOS 自带 BSD grep 会把 `{` 当 BRE 量词的一部分——`grep -rho "{#p1-xxx}"` 会**静默返回 0**，让人误判「锚点没落盘」）**：2026-12-18 实测，写完新题后自查锚点：`grep -rho "{$a}" docs/ | wc -l` 返回 **0**，而 `grep -n "p1-xxx" file.md` 明确显示锚点就在第 6611 行——**排查差点误判成「编辑没生效」，实际是命令写错了**。
> - **根因**：BSD grep 的 BRE 里 `{` 不是普通字符（与 `\}` 配对时是区间量词），`"{#p1-xxx}"` 里的 `{` 破坏了模式 → 匹配不到任何行，**且不报错**。
> - **正确写法**：用 `-E` + 字符类，别让 `{` 参与量词解析：
>   ```bash
>   grep -rhoE "{#[pP][0-5]-[^}]*}" docs/ | tr 'A-Z' 'a-z' | sort | uniq -c
>   ```
> - **通用纪律**：**任何"计数为 0"的命令结果，先用 `grep -n <字面量> <文件>` 直查一次再下结论**——尤其是"我刚写的东西不见了"这种场景，先排除命令写错，再怀疑写入失败。

> **坑 166（`gap-audit` 报低分 / 探针报空白 ≠ 真缺口——**录题前必须打开既有题的正文读一遍**，本轮因此砍掉 3 道候选）**：2026-12-18 实测，`gap-audit.py` 给出「一个完整的 agent 测试，你关注哪些地方，具体每一层怎么测试」0.18、「宏队列和微队列有什么联系」0.13 等低分项，看起来是缺口；**逐题打开既有题正文后发现它们全都已覆盖**：
> - 「**Agent 每层怎么测**」→ `{#p1-agent-fake-llm-testing-boundary}` 里已有完整的「**假模型能验 / 不能验**」分层对照表（提示词拼装层 / 工具契约层 / 控制流层 / 模型智能层）；
> - 「**多知识库路由**」→ `{#p0-rag-intent-routing-multikb}` 正是该题（「意图判断不准时，RAG 怎么保证检索到正确的知识库」）；
> - 「**元素提升到合成层**」→ `docs/06.01.engineering/06.performance/03.rendering-runtime.md` 有整节合成层（含 `will-change` / `translateZ(0)` / Layers 面板 / 滥用导致显存暴涨）。
> - **判据升级**：坑 20 / 30 只说「探针报空白要手工 grep 复核」，本条补上**「grep 复核」还不够**——标题里没有对应词**不代表内容没覆盖**（既有题常换一种说法表述同一考点）。**正确做法是：按候选考点定位到既有题所在文件，把该文件里相关题的 `<Answer>` 正文读一遍再决定录不录**。
> - **代价**：多花一轮阅读，但避免了「同域第 5 题」（本轮 AI 学科 135 题里已有 9 题在讲 RAG、10 题在讲 MCP，再加同义题会稀释题库）。
> - **反例也要防**：同一条纪律反过来用——**既有题正文覆盖了某个考点，不代表该考点在"另一种问法"下已被完整回答**。本轮「Agent 分层测试」被判已覆盖后，改从**「RAG 切块策略选型」**这个既有题只覆盖了「机制实现」而未覆盖「**失效边界与选型判据**」的角度切入，才拿到真正的新题。
>
> **坑 167（牛客搜索页的预览摘要与详情页 `content` 是两条独立的截断线——**主题对不上就整条弃用**，不能只看预览就录题）**：2026-12-19 实测，搜索页里阿里飞猪那条的**预览**是「RAG 评估」题面，按预览本该录「**实体别名/方言别称导致向量检索漏召回**」这一题；但抓到的 `content` 只有 **511 字符**，内容却是**另一场「暑期实习系统设计」**——**两者主题完全不同**。
> - **机理**：预览取自 SSR 的摘要字段，`content` 走的是另一条截断逻辑（可能只取正文首段），**两边独立截断、互不保证一致**。这是坑 123 的变体，但本轮形态更严重：**不是内容不符，是主题完全错位**。
> - **处置**：预览**只能当题面线索**，成题前**必须与全文对一句主题**；主题对不上 → **整条出处弃用**，宁可这一轮少录一题。
> - **连带纪律**：证据不足时**宁缺毋滥**（本轮因此主动砍掉 1 道候选题，而不是拿错内容凑数）。
>
> **坑 168（对同一文件**相邻区块**连续 `edit`，第二次编辑的 `old_string` 可能匹配到上一次编辑后残留的重复段落——导致两个小节内容粘连）**：2026-12-19 实测，用 `edit` 连续改 q3 草稿的两个相邻小节，第二次编辑后出现 **`**2. MCP 2026-07-28...**` 被拼到上一段末尾、且第 2 节出现两份** 的粘连。
> - **自查手段**：每次编辑后跑 `grep -c "^\*\*[0-9]\. "` 数小节数，**对不上就是粘连了**。
> - **修法**：草稿在 `/tmp` 时**直接 `write` 整体重写该草稿文件**（重写无风险）；仓库文件不要整体重写，改用**精确锚点定位**（先 `python3` 打印该行的 `repr()`，再按唯一尾串匹配）。
> - **处置纪律**：**从文件末尾往上改**（先改后面的段落），避免前面的改动影响后面的 `old_string` 匹配。
>
> **坑 169（字数统计脚本必须锚定「锚点之后的第一个 `<Answer>`」——向后搜会跨到下一题、把两题字数算到一起）**：2026-12-19 实测，`/tmp/measure.py` 若用 `t.index('<Answer>')` 取到的可能是**下一题**的 `<Answer>`（题与题之间都叫 `<Answer>`），导致本轮四道新题字数全部虚高一截。
> - **正确口径**：取**该题锚点之后**的第一个 `<Answer>`：`i = t.index(ANCHOR); j = t.index('<Answer>', i)`。
> - **草稿态例外**：草稿是**纯正文文件**（不含 `<Answer>` 包裹）时可直接整文件统计，但**写回仓库后必须用 `spec-audit.py` 复核**（它按 `<Answer>` 分段统计，这才是门禁口径）。
> - **阈值**：`spec-audit.py` 的 `MIN_CHARS=300 / MAX_CHARS=4000`（去围栏代码、去空白后统计）；**贴近 4000 时要留余量**，压字数按「先删重复清单 → 再删冗余措辞 → 再压延伸阅读的括号注释 → 最后才动核心段落」的顺序。
>
> **坑 170（`fetch-nowcoder-posts.py` 的 id 形态是随机的——**一个 id 抓不到不代表整批无效**，换个 id 就能拿到）**：2026-12-19 实测，同一批 5 个 id 里 `feed/main/detail` 形态命中 2 个、`discuss` 形态命中 3 个；`919634965879324672` 连续 3 轮只返回 **6375 字节壳页**（`content_len=0`），而 `929182554303787008` 同批拿到 **9790 字符正文**。
> - **纪律**：**不要因为一个 id 抓不到就判整批无效**（坑 158 已记，本轮再次验证）——**换成另一个 id 就能拿到**。
> - **判据**：以 `content_len` 为准判断是否拿到正文，**不要用返回的字节总数**判断（壳页也有几千字节）。


> **坑 171（`fetch-nowcoder-posts.py` 返回壳页时，`discuss` 形态可能仍是唯一能拿到正文的那一种——先用 `curl` 探活再决定信不信脚本）**：2026-12-20 实测，抓 `942760487782043648`（字节 Agent 秋招一面）时脚本两轮都返回 **6,354 字节壳页、`content_len=0`**；但用 `curl` + Chrome UA + `Cache-Control: no-cache` + cache-busting 查询串直接抓 **`/discuss/942760487782043648`** 得到 **319,767 字节**、`<title>` 正确、正文 **24,683 字符**；而同一 id 的 **`/feed/main/detail/` 形态反而是 129,765 字节的通用壳页**（`<title>` 是「牛客网 - 找工作神器…」）。
> - **处置顺序**：① 脚本返回 `content_len=0` **不要直接判「这个帖没价值」**（坑 158 / 170）；② 改用 `curl` **两种形态各探一次**，判据是 `<title>` 含目标帖标题 + 体积；③ 命中后用脚本的 `content_of()` 抽正文（**该函数已按坑 157 走 `prefetchData[*].ssrCommonData.contentData` 入口**，可直接复用，不必重写解析）。
> - **附带**：坑 158 记的「壳页体积 124,647 字符」在本轮实测为 **129,765 字节**——**壳页体积会变**，所以阈值只能当粗筛，**`title` 才是判据**。
> - **一句话**：`fetch-nowcoder-posts.py` 是**批量便利工具**，不是**可靠探针**；单帖定位以 `curl` + 双形态 + cache-busting 为准。
>
> **坑 172（「某协议只提供发现、不提供验证」这类断言，必须回规范原文确认「没有」，不能因为文档没提就以为在别处有）**：2026-12-20 写「自报能力不可信」这题时，需要一条**可核的 L0 断言**——MCP 2026-07-28 **通篇没有定义任何「验证服务端能力声明为真」的机制**。这条断言的**方向是「缺失」**，比「存在某功能」更难核：*缺失*不能靠「没搜到」证明。
> - **做法**：把「缺失」换成**可核的替代表述**——「规范提供了 `server/discover` 的**发现**与 `ttlMs` / `cacheScope` 的**缓存**，但**没有定义验证机制**」；并**列出已确认存在的相关章节**（`server/discover.mdx`、`server/utilities/caching.mdx`、`server/tools.mdx` 的注解不可信口径），让读者能自己复核「发现 / 缓存 / 授权」三条都在、唯独没有「验证」。
> - **配套**：`repos/specification/docs/specification/2026-07-28/` 下**只有 6 个已发布版本目录**（`2024-11-05` / `2025-03-26` / `2025-06-18` / `2025-11-25` / `2026-07-28` / `draft`）——**断言「规范里没有 X」之前，先把整棵目录树列一遍**（坑 90 的纪律），确认不是「在另一个文件里但你没翻到」。
>
> **坑 173（正文与代码示例对同一事实的表述必须逐条对齐——只写在正文、没落进代码，lint 与构建都查不出来）**：2026-12-20 写 Plan Mode 题时，正文写明「内置只读命令集**包含只读形式的 `git`**」，而代码里的 `READ_ONLY_COMMANDS` 集合**只有 12 个裸命令、没有 `git`**——于是 `shellNeedsApproval('git status', true)` 返回 `true`，**正文与代码正好相反**。**三道门禁（question-lint / spec-audit / build）全绿**，因为它们只看 MDX 结构与语法。
> - **处置**：**代码示例里出现的每个「事实名词」，都要能在正文里找到对应句子，反之亦然**——本轮靠**实跑断言**（`assert(shellNeedsApproval('git status', true) === false, ...)`）当场暴露，随后按坑 103「**发现矛盾就改代码，不是改结论**」补了 `READ_ONLY_GIT_SUBCOMMANDS`（`status` / `log` / `diff` / `show`），并把 `git push` 判成需审批。
> - **延伸**：**同一轮的第二个 bug 也是同一类**——`probe()` 在「预算耗尽」分支写成 `effectiveTrust(e, Date.now())`，语义是「按真实时钟重算信任度」，而本意是「不升级」；实跑时因为夹具用的是假时间戳 `now = 1_000_000`，这个分支恒返回降级后的 `self_declared`，断言直接失败。**教训：带时间参数的夹具必须把 `now` 显式传进被测函数**，否则「真实时钟」与「假时钟」混用，失败原因会被误读成业务逻辑错。
>
> **坑 174（新 L2 通道的题面可能用 HTML `<h2 id="q-NNN">` 而不是 Markdown 标题——按 `^#{2,4}\s+.+\{#...\}` 抽会静默 0 条）**：2026-12-21 实测，新通道 `WeThinkIn/AIGC-Interview-Book`（5452 stars，2026-12-20 仍有更新）的 `AI Agent基础/` 目录下 10 个文件共 **294 道面试题**，每题结构是 **`<h2 id="q-023">面试问题：为什么不同模型需要不同 Tool Call Parser？</h2>` + `**难度评分：⭐⭐⭐⭐ (4/5)  |  考察频率：⭐⭐⭐⭐ (4/5)**` + 正文**。
> - **坑 59「0 命中 = 格式没认出来」又一次生效**：用本库惯用的 Markdown 标题正则抽，**返回 0 条且不报错**——因为它用 HTML `<h2>` 不用 `##`。**正确抽法**：`re.finditer(r'<h2 id="q-\d+">\s*(?:面试问题：)?(.+?)\s*</h2>', body, re.S)`。
> - **附带能力**：每题带 **难度 ⭐ 与频率 ⭐ 双标注**——**取题时优先挑 `考察频率 ≥4` 的**（本轮 294 题里 **258 题频率 ≥4**），这比"从 294 题里凭感觉挑"有效得多。
> - **配套**：**发现新通道的路径是「牛客搜索页的预览正文里提到了某个 GitHub 仓」**——本轮从牛客 `962341885882671104` 的预览里读到「AIGC-Interview-Book」，用 GitHub API 核仓（`api.github.com/repos/<owner>/<repo>` 拿 `created_at` / `pushed_at` / `stargazers_count`）后确认它是 L2 可用，再按 Contents API 列出目录。**不要凭仓库名猜 URL**。
> - **克隆到大仓时**：`--depth 1 --filter=blob:none` 仍可能因大仓（12843 文件）**传输超时**（实测 `curl 28 Operation too slow`）；**重试即可**，本轮第二次成功。
>
> **坑 175（答案里的「阈值」必须先定死是「绝对量」还是「相对量」——实跑会当场暴露混用）**：2026-12-21 实测，写「回归下降不超过 1%」的判定时，初版把 `baseline` 当分母算**相对降幅**（`drop / baseline`），于是 **95%→94%（-1.05%）被判失败、80%→79%（-1.25%）也判失败**——**同一件事两个说法，且都越过了 1% 阈值**。改用**绝对百分点**（`(baseline - current) * 100`）后，两组一致。
> - **配套**：绝对量口径下还要处理**浮点尾差**——`0.95 - 0.94 = 0.010000000000000009`，乘 100 后是 `1.0000000000000009`，**直接 `> 1` 判定会误判**。**做法**：`Math.round(x * 1e6) / 1e6` 先取整再比。
> - **通用纪律**：**写「阈值型」代码前先问一句「这个阈值是绝对的还是相对的」**——不先定死口径，实跑时看到的是"数字不对"，而不是"口径错了"，很容易改错方向。与坑 128（夹具让最优解顶到网格边界）同族：**都是"看起来像算法问题，其实是口径/夹具问题"**。
>
> **坑 176（`git clone` 到共享镜像时，若仓很大且网络拥塞，`--filter=blob:none` 也可能超时——但「超时」不等于「通道不可用」）**：2026-12-21 实测，`WeThinkIn/AIGC-Interview-Book`（12843 文件）第一次 `git clone --depth 1 --filter=blob:none` 报 `RPC failed; curl 28 Operation too slow`，**第二次直接成功**（耗时约 2 分钟）。**处置**：镜像 clone 失败时**直接重试一次**再判定通道枯竭——坑 15 的看门狗纪律同样适用于 clone（单次失败可接受，连续失败才说明网络有问题）。
> - **配套**：**采集不必等镜像**——本轮是**先从 GitHub raw 逐个文件下载**（`raw.githubusercontent.com` 走的是完全不同的链路，实测更稳），**采集完成后才把仓补进镜像**用于留 `repos/<仓>/<相对路径>:<行号>` 的出处引用。
>
> **坑 177（`AIGC-Interview-Book` 这类"题库型 L2 源"要按「题型分布」过滤，不能只看难度与频率）**：2026-12-21 实测，该仓 `AI Agent基础/` 294 题里**混有训练侧与通用工程题**（微调、梯度、数据并行那类），按本库既有口径（"AI 工程与前端"定位，不收训练岗题）**不录**。→ **取题时除了看 `考察频率`，还要看题面属于哪个学科域**；**频率高但超出学科定位的题，同样不录**（与坑 45「Hub 主站混算法题/行为题/战略题」的处置同源）。
> - **配套**：这批文件里还有一批**题面是"设计题"而非"知识点题"**（如「企业 Agent 平台怎样组织控制面与执行面？」），这类题**缺可引的 L0 规范原文**（MCP / Anthropic / vLLM 官方文档里都没有"控制面/执行面"这套术语）——按坑 21 与坑 148 的纪律（**核不到 L0 就不录，宁可留缺口**），本轮**主动放弃**了这类候选，只录了 L0 可核的 4 题。
> **坑 178（答案里的 TypeScript 代码不能带参数属性——Node 的 `--experimental-strip-types` 不支持，跑了直接报 `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX`）**：2026-12-23 实测，写 SSE 续传题时用了 `constructor(private readonly retention = 1000) {}` 与 `constructor(public readonly earliest: Seq) {}`，`node --experimental-strip-types` 直接抛 `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX`（Node 只做**类型擦除**、不做**代码变换**，参数属性需要后者）。→ **答案正文里的「规范实现」代码一律用「声明字段 + 构造函数体内赋值」的写法**（`private readonly retention: number;` + `constructor(retention = 1000) { this.retention = retention; }`），这样正文代码**可以被读者直接贴进 `node --experimental-strip-types` 跑通**；也顺带避开 tsx / esbuild 的版本差异。
>
> **坑 179（答案里的「自测用例」必须从正文代码块里抽出来跑，不能另写一份"等价的"测试——两份代码对不上时，正文描述就是错的）**：2026-12-23 实测，先写了一份独立测试文件再另抄一份进正文，结果**正文里的 `ReplayLog` 与测试里的 `ReplayLog` 行为不一致**（游标过期条件 `lastSeq + 1 < earliest` 在 `lastSeq=3, earliest=4` 时**并不**过期——测试用例的保留窗口边界算错了），**正文描述「游标过期要抛错」在测试数据下根本不触发**。→ **固定流程：从写好的 `.md` 里正则抽第一个 ```typescript 围栏 → 拼上断言文件 → `node --experimental-strip-types` 跑 → 断言全绿才算这题写完**。这样「正文代码」与「实测代码」**物理上是同一份**，不存在漂移。
>
> **坑 180（`spec-audit.py` 的 4000 字上限对新题是紧约束——改一两句就可能越界，要按 ~3500 字目标留余量）**：2026-12-23 实测，本轮三题正文（去围栏、去空白）分别落在 **3451 / 3419 / 3928 字**，其中身份分离题初稿 **4016 字直接越线**（WARN「正文超长（注水）」）。→ **写题时先按 3400~3500 字目标起草**，把「原理解析」的小节压到 6 段以内；超了就先删解释性铺垫，**不要**去改 `spec-audit.py` 的阈值。
>
> **坑 181（`AIGC-Interview-Book` 的 `q-NNN` 编号在**文件内不连续**，且不按出现顺序——按「序号递增」找题会整片错位）**：2026-12-23 实测，`07_企业级Agent平台与产品落地高频考点.md` 里的 qid 实际顺序是 `101 / 002 / 003 / 004 / 005 / 102 / 006 / 007 / 008 / 009 / 029 / 030 / 031 / 103 / 010 / 011 / 012 / ...`——**分组编号（1xx）穿插在普通编号（0xx）中间**。→ **只能按 `<h2 id="q-NNN">` 的 NNN 精确匹配定位**（坑 174 的抽取脚本已在做这件事）；**不要**用「第 N 个 `<h2>` 就是第 N 题」这类位置假设，也不要用「qid 递增」判断顺序。

>

---

## 8. 复盘（每轮结束必做）

每轮刷新后，把**新发现的坑**回填到本技能（尤其第 3、4 节的「坑 N」列表），把**新的版本基线**回填到 `contributors/authoritative-sources.md` 的版本基线表。技能的价值来自累积，**不要写成一次性文档**。

---

## 参考

- `references/sources.md` —— 数据源清单、克隆 URL、采集脚本用法、已知缺口
- `scripts/refresh-sources.sh` —— 数据源镜像刷新
- `scripts/gap-audit.py` —— 面经差集与主题空白分析
- `scripts/fetch-nowcoder.py` —— 牛客面经只读抓取
- `scripts/search-nowcoder.py` —— **牛客搜索页多关键词扫描**（2026-12-10 新增）：按坑 131 的「标题在前、容器在后」配对标题与预览、坑 76 的 `placeholder-text` 抽取、坑 139 的**按帖记录 URL 形态**、坑 77 / 124 的**跨关键词全局去重**；用法 `python3 scripts/search-nowcoder.py '["关键词A","关键词B"]' <间隔秒>`，产物落在 `/tmp/ncsearch/`。**注意频控**：连续抓取会返回 6KB 骨架页，**冷却约 2 分钟后同一关键词恢复**
- `scripts/fetch-nowcoder-posts.py` —— **牛客详情页批量抓取**（2026-12-10 新增）：**`feed/main/detail` 与 `discuss` 两种形态都试**，并且**强制校验 `<title>` 与体积**（坑 142：体积正常但标题是通用标题 = 拿到的是推荐流而非正文；多个 id 返回完全相同字节数 = 缓存命中同一页）；用法 `python3 scripts/fetch-nowcoder-posts.py '["<post_id>", ...]'`
- `scripts/hub_extract.py` —— Agent Interview Hub 主站 **Q&A 型分节**提取（锚点法 + 编号前缀法，见坑 53/54/57）
- `scripts/hub_headings.py` —— Agent Interview Hub 主站 **指南型分节**的概念标题提取（h1~h4，见坑 57）
- `scripts/candidate-score.py` —— 候选打分（只扫「题目标题 + slug」的 CJK 2-gram 排序，判定仍靠 grep，见坑 4/49/58）
- `scripts/table-lint.py` —— **GFM 表格塌陷检测**（2026-12-17 新增，见坑 162）：默认 **build 模式**扫 `build/**/*.html`，找出「本该是表格、却塌成裸管道段落」的地方（**零误报**，判据是段落里有 ≥2 行像表格行，**不能只找 `<p>|`**）；`--source` 模式定位源码 file:line（围栏感知、按块分组，**分隔行与表头的列数必须一致**）。**上线前必跑**。
