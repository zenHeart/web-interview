# 数据源清单与采集说明（question-bank-refresh）

配套技能：`../SKILL.md`。本文件是**清单与已知缺口**，流程与铁律看 SKILL.md。

---

## 一、数据源分三层

| 层 | 含义 | 典型来源 | 能否直接当事实源 |
| :--- | :--- | :--- | :--- |
| **E** | 本机一手实证 | `careers/.../mianjing.json`（385 条真实面经，含公司/岗位/出现次数） | ✅ 可以 |
| **L0** | 官方规范 / 源码 / CHANGELOG | `repos/specification`、`repos/proposals`、`repos/rolldown`、vitejs/core 官方 API | ✅ 可以（版本断言必须走这一层） |
| **L1** | 核心维护者 / 官方博客 | vite.dev/blog、react.dev/blog、tc39 会议记录 | ⚠️ 官方声称的写法要标注 |
| **L2** | 真题库仓 / 一线面经帖 | `repos/interview-question`、`repos/front-end-interview-handbook`、牛客 | ✅ 可以（但需标注出处） |
| **L3** | 广角聚合 / 搜索引擎 | careerstack、各类题单站、搜索摘要 | ❌ **只作线索** |

---

## 二、克隆清单

由 `scripts/refresh-sources.sh` 维护，目录扁平化在 `repos/`。

### L2 真题仓（`--depth 1`）

| GitHub | 本地目录 | 最后更新（2026-10-20 实测） | 价值 |
| :--- | :--- | :--- | :--- |
| `pro-collection/interview-question` | `interview-question` | 2025-09-07 | ★★★★★ 1163 题，**带热度与出题公司标注**；连续期收录 Nginx / 微前端 / 工程化真题。**AI 方向为零** |
| `yangshun/front-end-interview-handbook` | `front-end-interview-handbook` | **2026-10-05** | ★★★★★ 唯一仍活跃且含 AI 面经的仓（OpenAI / Harvey / Canva / Microsoft / Discord 轮次） |
| `h5bp/Front-end-Developer-Interview-Questions` | `Front-end-Developer-Interview-Questions` | 2026-03-12 | ★★ 145 条，但绝大多数是 "What is X" 英文教材题，**需大量剔除** |
| `ElemeFE/node-interview` | `node-interview` | 2018-11-26 | ★★ Node 经典题，题库已基本覆盖 |
| `CavsZhouyou/Front-End-Interview-Notebook` | `Front-End-Interview-Notebook` | 2022-11-28 | ★★ 基础题为主 |
| `haizlin/fe-interview` | `fe-interview` | 2025-10-27（批量重提交，内容实为 2019-2020） | ★★ 体量大但陈旧 |
| `evestorm/front-end-interview` | `front-end-interview` | 2025-01-03 | ★★ 本地只有标题，正文在 Notion |
| `abc-club/free-resources` | `free-resources` | 2022-04-21 | ★ 链接索引 |
| `MaxAbramchuck/awesome-interview-questions` | `awesome-interview-questions` | 2024-07-29 | ★ 纯链接聚合 |
| `Awesome-Interview/Awesome-Interview` | `Awesome-Interview` | 2020-09-25 | ★ 链接索引 |
| `scottaohara/accessibility_interview_questions` | `accessibility_interview_questions` | 2021-12-22 | ★★★ **真题形态最佳**（conversation starter 式），但方向不在优先列表 |
| `DopplerHQ/awesome-interview-questions` | `awesome-interview-questions-doppler` | 2024-07-29 | ★ 纯链接聚合 |

### L0 官方仓（`--depth 1 --filter=blob:none`）

| GitHub | 本地目录 | 用途 |
| :--- | :--- | :--- |
| `modelcontextprotocol/specification` | `specification` | **MCP 协议版本与破坏性变更核对**（`schema/`、`docs/specification/*/changelog.mdx`、`seps/`） |
| `tc39/proposals` | `proposals` | Stage 表（`README.md`）+ `finished-proposals.md` 的 ES 版本映射 |
| `tc39/proposal-signals` | `proposal-signals` | Signals 提案状态（**已停更 2025-08，仅作背景**） |
| `rolldown/rolldown` | `rolldown` | Rolldown 版本与 CHANGELOG |
| `web-infra-dev/rspack` | `rspack` | Rspack 主版本与包版本 |
| `biomejs/biome` | `biome` | Biome 状态 |
| `vitejs/vite` | `vite` | Vite 版本与 `rolldown` 依赖位置 |
| `module-federation/universe` | `universe` | 模块联邦 |
| `reactjs/rfcs` | `rfcs-react` | **已停更（pushed_at 2024-06），不可作一手依据** |
| `vuejs/rfcs` | `rfcs` | **已停更（2023-10），不可作一手依据** |
| `vuejs/core-vapor` | `core-vapor` | **已声明不再维护**，README 指向的分支已不存在 |
| `WebAssembly/spec` / `WebAssembly/gc` | `wasm-spec` / `wasm-gc` | Wasm 规范版本与 GC 归属 |
| `gpuweb/gpuweb` | `gpuweb` | WebGPU 规范（注意仓名是 `gpuweb/gpuweb`，不是 `gpuweb/webgpu`） |
| `preactjs/signals` / `solidjs/solid` / `sveltejs/svelte` | `signals` / `solid` / `svelte` | 响应式范式 |
| `vercel/ai` / `vercel/next.js` / `openai/openai-agents-python` / `huggingface/transformers.js` | `vercel-ai` / `nextjs` / `openai-agents-python` / `transformers-js` | AI 工具链 |

---

## 三、外部渠道（不进仓库，只在采集时用）

| 渠道 | 用途 | 采集方式 | 注意 |
| :--- | :--- | :--- | :--- |
| **牛客搜索页（本轮新增的第三条真题通道）** | **发现新的 AI/Agent 面经帖**——`mianjing.json` 停更后唯一还活着的真题增量来源 | `curl -sL -A "<Chrome UA>" "https://www.nowcoder.com/search/all?query=<关键词>&type=all&page=<N>"`（SSR 渲染，无需登录） | 结果链接用 **`/feed/main/detail/<id>`**（`/discuss/<id>` 部分帖子返回 404 壳）；**预览正文在 `class="feed-text ..."` 块里，直接含真题题面**；牛客频控仍在，连抓会返回骨架页。见 SKILL.md 坑 63 |
| **`llm-master` 面经仓（L2，2026-11-10 新增；2026-11-11 摸清目录规模）** | **高价值面经正文源**（带答案的完整解析） | 目录清单：`curl -sL "https://api.github.com/repos/youngyangyang04/llm-master/contents/docs/interview/llm"`（返回带 `size` 的文件列表）；正文：`https://raw.githubusercontent.com/youngyangyang04/llm-master/main/docs/interview/llm/<文件名>.md` | GitHub raw 直取；`mianjing.json` 的 `source_url` 指向 `github.com/youngyangyang04/llm-master/...` 时即属本通道（**L2 可用**）。**该目录实为 30 个文件 / 约 696KB，此前只开采过 1 个——按 `size` 降序开采，优先最厚的**。这批文件是「文章体」：问句散落在引号块与「面试官问：」行里，**不能按标题抽**（见 SKILL.md 坑 72）。逐题必须做覆盖判定，见 SKILL.md 坑 68 |
| **`llm-master` 的 `company/` 子目录（L2，2026-12-01 首次开采；2026-12-05 二次开采）** | **此前从未被任何一轮取用的 10 个公司面经文件**，含快手 / 米哈游 / 理想 / 百度 / 美团 / 阿里淘天等 | `curl -sL "https://api.github.com/repos/youngyangyang04/llm-master/contents/docs/interview/llm/company"`（返回带 `size` 的清单）；正文：`https://raw.githubusercontent.com/youngyangyang04/llm-master/main/docs/interview/llm/company/<文件名>.md` | **这批文件的 frontmatter 带 `faq:` 列表**（形如 `- q: "问题？"` / `a: "答案"`），**一条正则抽干净**；与**顶层那批无 `faq:`、问句散落正文**的文件是**两种题型，必须先判型**（见 SKILL.md 坑 105）。**2026-12-05 修正（坑 125）**：`company/` 下 **10 个文件并非全部是 FAQ 型**——实测 **6 个带 `faq:`**、**4 个是正文型**（如 `20260818alibaba_taotian_agent_interview.md` / `20260919bytedance_fanqie_agent_intern_interview.md` / `20261010lixiang_intelligent_application_interview.md` / `20261015alibaba_qianwen_rag_interview.md`），**正文型用 FAQ 正则抽会静默 0 条**。此前录题来源：**美团实习** → 短 query vs 长 chunk（Q「三五个字的 Query 怎么和一两百字的 Chunk 比较？」）、知识库更新后旧向量失效（Q「知识库更新后，旧向量如何失效？」）、RAG vs Agent 自己 grep；**百度** → 上千工具的选型命中率（Q「Agent 接入上千个工具，如何提高工具选择命中率？」）；**快手** → 可观测性指标口径、KV Cache 前缀复用（后者已被既有题覆盖，不录）。**2026-12-05 新增来源**：**淘天** → Harness 相比 ReAct 和 MCP 增加了什么 / 代码 Agent 收到需求后模型返回的是代码还是工具调用；**字节番茄** → Planner、Worker、Reviewer 应该使用相同工具吗；**理想** → 用大模型做意图分类就能算完整 Agent 吗；**千问 RAG** → 多跳检索和多 Query 检索有什么区别；**小红书** → Agent 评测回放流程、观测平台查询优化（正文型） |
| **牛客搜索页（2026-12-05 复测：13 组关键词 id 并集不增）** | **发现新的 AI/Agent 面经帖**——`mianjing.json` 停更后唯一还活着的真题增量来源 | `curl -sL -A "<Chrome UA>" "https://www.nowcoder.com/search/all?query=<关键词>&type=all&page=<N>"`（SSR 渲染，无需登录） | 结果链接用 **`/feed/main/detail/<id>`**（`/discuss/<id>` 部分帖子返回 404 壳）；**预览正文在 `class="feed-text ..."` 块里，直接含真题题面**；牛客频控仍在，连抓会返回骨架页。见 SKILL.md 坑 63。**2026-12-05 实测**：6 组主词 + 7 组扩展词各返回 **90 个 distinct id**，但**两轮并集仍是 90**——扩展词**零增量**（搜索结果高度同质）。**必须做跨关键词 id 并集比对**（坑 124），增量枯竭时应转向 `llm-master` 等其它通道 |
| **牛客搜索页（2026-12-07 批次：本轮唯一有效增量通道）** | **发现未开采 AI/Agent 面经帖**——语料池差集恒为空时的唯一来源 | `curl -sL -A "<Chrome UA>" "https://www.nowcoder.com/search/all?query=<关键词>&type=all&page=1"` | **4 组关键词 → 47 个 distinct post id，全部 47 个从未开采**（坑 124/131：必须做跨关键词 id 并集比对；解析器必须按 DOM 位置配对「标题在前、容器在后」，且 `/feed/main/detail/` 与 `/discuss/` **两种链接形态都要枚举**——只抓前者会得到「0 条结果」的假象）。**本轮开采并录题的高价值帖**：<br/>· `nowcoder.com/feed/main/detail/925738d51a77467d9f546aec46de588a`（**米哈游 Agent 方向一面**，含 19 题完整清单）→ **Agent Loop 终止判据（`tool_calls` 与「最终回答」标记冲突）**、**工具返回 500K 而模型只有 200K 的分层压缩**。L0 = Claude Agent SDK 官方 `agent-sdk/agent-loop.md`（`max_turns` 计次口径、`stop_reason` 取值、`compact_boundary` 事件）+ Claude Code 官方 `context-window.md`（限额型事实）+ MCP 2026-07-28 `server/tools.mdx`（`isError` 语义）<br/>· `nowcoder.com/feed/main/detail/1a1b6af64ee440ffb7919636cacd803a`（**网易有道 Agent 岗**）→ **本轮显式输入与历史记忆的冲突仲裁**。L0 = Claude Code 官方 `memory.md`（"if two instructions contradict each other, Claude may pick one arbitrarily"、`/doctor prompt-audit`、规则文件只是上下文不是强制配置）<br/>· `nowcoder.com/feed/main/detail/37a6706cba234b39a5725d5f7a1cc61b`（**小红书 Agent 二面**，本轮抓取仅 182 字节、**题面取自搜索页预览**）→ 「多条记忆内容出现冲突时怎么处理」「个人长时记忆方案的存储与分层」<br/>**本轮未录**：网易有道的「agent 权限是怎么做的」（已被既有 `{#p1-rag-permission-aware-retrieval-access-control}` 与 `{#p1-agent-credential-isolation-tool-authz}` 覆盖）、「为什么选择用 RAG 而不是文件系统做记忆模块」（已被既有 `{#p1-agent-memory-markdown-vs-vector-store}` 覆盖） |
| 牛客面经帖 | 一线真实面经（2026-09/10 仍在更新） | `scripts/fetch-nowcoder.py` | SSR 内联 JSON；`desc` 常被截断，优先取 `content`；有频控 |
| 牛客题库页 | 公司真题 | 只读 | 多数需登录 |
| **牛客 AI Agent 专场面经（2026-09/10 高频）** | 一线真题的主要增量来源 | `scripts/fetch-nowcoder.py <url>` | 2026-10-20 已核到并录题的高价值帖：<br/>· `nowcoder.com/feed/main/detail/8ee12044e8284a8d8d6140dc2d0840ff`（深圳外企 Agent 开发 18 问）→ 工具定义膨胀/两层工具调用/意图识别/企业 Word·PDF RAG/召回质量<br/>· `nowcoder.com/discuss/800426409796624384`（蚂蚁国际一面 19 问）→ NDCG/搜索排序指标/重排序/Agent 评测<br/>· `nowcoder.com/feed/main/detail/54b3374bbfec494dba76294891edd9b4`（金山办公大模型实习一面）→ ROUGE 计算原理/LCS |
| **牛客 AI Agent 专场面经（2026-10-21 批次）** | 本轮 6 道新题的一线出处 | `scripts/fetch-nowcoder.py <url>` | 已核到并录题的高价值帖：<br/>· `nowcoder.com/discuss/860538803759386624`（**AI-Agent 面试题汇总 - 大模型篇**）→ **位置编码 RoPE/ALiBi**、**复读机退化生成**（正文在 11500 字符处被作者截断，见坑 28）<br/>· `nowcoder.com/feed/main/detail/54b3374bbfec494dba76294891edd9b4`（金山办公大模型实习一面）→ **vLLM 原理与 batch 优化**（同帖另问「知道哪些位置编码？」）<br/>· `nowcoder.com/discuss/800426409796624384`（蚂蚁国际一面 19 问）→ **A2A 协议与 Agent 间通信**<br/>· `zchary1106.github.io/agent-interview-hub/question-signals.html`（L2 面经信号站，**带独立来源数、公司与轮次标注**）→ **Agent/Orchestrator/Harness/Runtime 四层职责**（4 个独立来源：字节/小红书/阿里）、**多步工具轨迹 Reward 与信用分配**（3 个独立来源：阿里/腾讯/字节） |
| **牛客 AI Agent 专场面经（2026-10-22 批次）** | 本轮 6 道新题的一线出处 | `scripts/fetch-nowcoder.py <url>` | **用「帖 id 差集」找未开采帖**（见 SKILL.md 坑 34）：`mianjing.json` 的 `sources` 里共 14 个 distinct 帖 id，减去已记录的 8 个即为未开采。本轮开采并录题的高价值帖：<br/>· `nowcoder.com/discuss/922659050167226368`（**字节跳动 AI Agent 开发岗面经 01~22 轮**，2026-08 集中面经，信息量最大）→ **RAG 父子索引**（面经21）、**LoRA vs QLoRA**（面经16）、**流式 ASR 的稳定前缀/临时结果/最终结果**（面经10）、**WER 降低但下游准确率下降**（面经10）、**业务状态机扩展到二十多种状态**（面经04，**未录**：属通用软件设计，非 AI 考点）、**多个 Agent 同时改文件的冲突**（面经01，**已被既有「多 Agent 并发协作三类冲突」覆盖**）<br/>· `nowcoder.com/feed/main/detail/2b4b7cf9b1ab45e58a60794d7d92cc68`（**真实公司 Agent 面试偏好**，2025-09-01）→ **审批后写操作的一致性保证 / 审批后是否该重新调用大模型**（#16、#17）<br/>· `nowcoder.com/feed/main/detail/657ebb5f2c74407485651aa37f75e825`（**网易 agent 测试一二面**）→ **Skill 路由命中率评测**（一面 #2、#3、#12，二面 #3）<br/>· `nowcoder.com/discuss/867788300126347264`（**字节 ai agent 评测实习生**）→ Skill 路由 / 上下文压缩（已被既有题覆盖）<br/>· `nowcoder.com/feed/main/detail/1baaa14d062541239527e3eb20228f47`（金山办公大模型实习二面，2025-01）→ RAG 切分策略（已被既有题覆盖）<br/>· `nowcoder.com/feed/main/detail/67dc21f616c5459f8699357a53a2c7d5`（Shopee AI 开发二面）→ 无新增考点 |
| **牛客 AI Agent 专场面经（2026-10-23 批次）** | 本轮 4 道新题的一线出处 | `scripts/fetch-nowcoder.py <url>` | **先算 post id 差集再定选题**（见 SKILL.md 坑 39：`mianjing.json` 15 个 distinct id，减去 `sources.md` 已记录的 9 个后剩 **6 个未开采**）。本轮开采并录题：<br/>· `nowcoder.com/discuss/891698510574153728`（**小米 AI Agent 一面（暑期）**，8 问带答案）→ **记忆持久化分层**（Q8「memory 的持久化是怎么做的？」，正文被作者截断，**问题完整可用**）、**小模型在 Agent 场景够不够 / 失败归因分解**（Q7「外部模型参数更大，14B 在 Agent 层面会不会不够？」）。同帖另问「自部署 vs 外部 API」「模型选型」「微调 vs spec coding」——后两者**已被既有题覆盖**，不录<br/>· `nowcoder.com/feed/main/detail/5c76e85cdaf14d6c9831662a788de453`（**金山办公 NLP 算法岗凉经**，24 届秋招）→ **ChatGPT 里的强化学习是怎么实现的**（加面 Q6）。同帖的「结巴分词 / 中文 BERT / LLM 中文分词」「数据并行 vs 模型并行」「DeepSpeed」**均不录**——前者已被 `00.concept.md` 的 Token/BPE 题覆盖（含中文 token 成本追问），后两者属训练侧工程、**超出本库「AI 工程与前端」定位**，且无 L2 面经热度支撑 |
| **牛客 AI Agent 专场面经（2026-12-01 批次）** | 本轮 4 道新题的一线出处 | `scripts/fetch-nowcoder.py <url>`；选题阶段先扫**搜索页预览**（坑 63 / 73 / 87） | **用搜索页做差集**（4 组关键词 → 16 个 distinct post id，**其中 13 个从未开采**；坑 77：必须全局去重，逐关键词计数会高估）。本轮开采并录题的高价值帖：<br/>· `nowcoder.com/feed/main/detail/6adeb7537f5945719b30bc3be4a54cf5`（**字节路网中台一面**，25 问）→ **Code Review Agent 的指标可信度**（Q9 规则冲突、Q11 平台底线 vs 业务规范、Q12~Q15 「准确率 43.8% 对吗 / 同行对比 / 31.7%→43.8% 怎么做到的」、Q22 **用户乱打标**）。同帖的 LRU 缓存题、Java 线程题**属通用八股，不录**<br/>· `nowcoder.com/feed/main/detail/58159306df52463ab75d72daa80d66df`（**美团 Agent 开发一面 日常**，21 问）→ **短 query 与长 chunk 的向量比较**（Q8）。同帖的 Milvus 内部机制、协程 vs 线程、Prompt Cache、Plan-and-Execute vs ReAct **均已被既有题覆盖，不录**<br/>· `nowcoder.com/feed/main/detail/b5bebf6b0a5246cbaca0418496ad5a2d`（**施耐德电气 AI 智能体开发**，12 问）→ **元工具 read/edit/bash 的实现差异**（含「拍快照比较 diff 还是比较原文 hash」）、**远程沙箱 vs 本地沙箱的取舍**。本轮**未录**：前者与既有 `{#p1-dedicated-tool-contract-vs-universal-shell}` 同域、且对比对象（DSH / Pi）无官方入口（见坑 104 条缺口表）；后者属通用工程选型、非 AI 考点<br/>· `nowcoder.com/feed/main/detail/00e141b2882d475f9e2cef913e3b9f62`（**杭州滴滴**）→ harness 1.8 废弃分段锁、ES 存向量。**未录**：属通用后端八股 / 已被既有向量索引题覆盖 |
| **Agent Interview Hub 主站（L2 面经聚合站，2026-10-24 新增）** | **本轮 7 道新题的一线出处**；单站体量远超 `question-signals.html` | `curl -sL "https://zchary1106.github.io/agent-interview-hub/"`（约 1.35MB，50 个 `<section>`） | ⚠️ **`question-signals.html` 只是该站的极小子集**（12 条信号），**主站才是主矿**——见 SKILL.md 坑 44。已核到并录题的高价值内容：<br/>· 「高频拷打题-牛客热帖」→ 工具设计、Memory 三分、Plan-and-Execute vs ReAct<br/>· 「Agentic RAG 与 GraphRAG 深度解析」Q20 → **GraphRAG 与传统 RAG 的区别**（Local / Global Search、Leiden 社区检测）<br/>· 「大模型推理优化与部署」Q23 → **投机解码原理**（draft-verify、接受率）<br/>· 「核心概念详解与参考答案」→ **MHA / MQA / GQA**、**MoE 如何扩大参数不增推理成本**、**Scaling Law**<br/>· 「Agent 安全与评估体系」→ **提示注入（直接 / 间接）与防御策略**<br/>· 「八股文完整答案集」→ **Reflection（Reflexion / Self-Refine）**<br/>· 每条带**难度 ⭐ 与频率 ★**标注且**含「参考答案」全文**——是本库目前唯一带答案正文的大规模 L2 源<br/>· ⚠️ 混有大量算法题 / 行为题 / 公司战略题 / 训练侧深度学习题，**必须先过滤**（见坑 45） |
| `web-features` (`data.json`) | Baseline 状态与日期 | CDN JSON | 1229 个 feature，可直接查 `status.baseline_high_date` |
| MDN BCD | 各特性各浏览器 `version_added` | CDN JSON | 体积大（~20MB），用脚本解析而非整读 |
| Chrome VersionHistory API | 当前稳定版 | 官方 API | — |
| web.dev / W3C / WHATWG | 官方博客与规范 | `web_fetch` | 区分「规范定稿 / 浏览器实现 / Baseline」 |

---

## 四、已知缺口（采集失败要如实记，不要用低置信内容填平）

| 缺口 | 影响 | 应对 |
| :--- | :--- | :--- |
| 牛客部分帖子正文需登录 | 该帖不可用 | 记为缺口，换其它帖；**不要**凭标题脑补正文 |
| 牛客频控导致骨架页 | 该轮抓取失效 | 隔开重试；`TITLE: 牛客网 - 找工作神器` 即判定未抓到 |
| 牛客「标题正常但抽不到正文」 | 该帖当轮不可用 | **判据是抓下的 HTML 里有没有 `"content":"` 字段**（与 host 无关，`api-cdn` 与 `www` 返回同一后端同一结果）；隔开约 1 分钟重试即可恢复；另注意正文极短的帖子会被 `extract_blocks` 的长度阈值判成未抓到 |
| 「中文分词原理」（结巴分词 / 中文 BERT / LLM 中文分词） | **2026-10-23 判定为重复覆盖**：`docs/06.03.ai/00.concept.md` 的「什么是 Token」题已含字符级/词级/子词级对比矩阵、BPE 时序流图，且**追问 1 就是「为什么早期 GPT-3 处理中文成本远高于英文」** | 不录——再录一题会与既有题争同一考点，违反单一考点原则 |
| 「Agent 路径震荡 / 无进展循环」 | **2026-10-23 判定为重复覆盖**：信号站 #12 的「动作与错误指纹去重、进展检测、失败预算」已写在既有「Agent = Model + Harness」题的**执行循环与停止条件**一节（步数预算 + 指纹去重 + 无进展检测三者缺一不可），并在 `coding.md` 的 Agent Loop 里有对应实现 | 不录 |
| 「延时消息 / 内存态持久化」主题空白 | 2026-10-21 确认为**真空白**（非探针假阳性）；**2026-10-22 二次复核仍为真空白** | **两轮均不录**——2026 面经池与 14 个镜像仓里都找不到该主题的 L2 一线出处，硬凑等于自拟题面；留待后续牛客出现相关帖再补 |
| 「同域并发连接数」主题空白 | **探针假阳性**（坑 20）：`docs/08.network/04.http/01-http-basics.md` 已写「同域最多 6 个并行连接」，探针正则匹配不到这种语序 | 不用录，也**不要**因为探针报错就改既有正文 |
| **「分布式训练 / 混合精度 / 梯度消失 / CUDA」等训练侧题** | Agent Interview Hub 主站里有完整的一组（DP/TP/PP/ZeRO、bf16 vs fp16、梯度消失爆炸、warp/block、70B 需要几张卡） | **不录**——与既有口径一致：本库定位是「AI 工程与前端」，不是训练岗；且 `sources.md` 已有先例（数据并行 / DeepSpeed 判为超范围）。**若将来扩到训练专题再开一轮** |
| **「HyDE / Step-back Prompting / Query Routing」等 RAG 检索技巧** | Hub「Agentic RAG」与「RAG 核心知识」两节各有成组技巧题，**全库 0 覆盖** | **本轮不录**——与既有「RAG 召回质量分层诊断与 Rerank 精排」考点相邻（都属于「召回后如何改善」），单独立题会争同一考点。**留作该题的追问扩展**更合适 |
| **「GPTQ vs AWQ」量化选型** | Hub「大模型推理优化与部署」节给出 GPTQ（Hessian 逐层量化）/ AWQ（激活感知量化，保护重要权重）/ GGUF / QAT 的对比 | **本轮不录**——`05.runtime-internals.md` 的 vLLM 题追问里已指向「量化解码」方向，再单开一题偏窄。**可作为 vLLM 题的追问补充** |
| **「ECharts」「水波纹动画」等前端窄知识点** | 3 个未开采牛客帖里唯一全库 0 命中的两项 | **不录**——一个是三方图表库用法、一个是纯 CSS 动画效果，**不足以支撑一道有区分度的面试题** |
| **并行工具调用（一次返回多个 `tool_calls` 的执行语义、依赖型调用如何串行、并行失败如何部分降级）** | **2026-11-14 已录**：新题 `{#p1-parallel-tool-call-execution-semantics}`；L0 = MCP 2026-07-28 `client/sampling` 的 Parallel Tool Use 一节（Claude 原生支持 / OpenAI `parallel_tool_calls: false` 可关 / Gemini 原生支持；**关闭并行不属于 MCP 核心规范**）+ Anthropic 官方 `parallel-tool-use.md`（每个 `tool_use` 都要回 `tool_result`、全部放在下一条 user 消息、`tool_result` 排在文本之前、不执行的调用也要回 `is_error: true`）+ OpenAI Agents SDK 的 `parallel_tool_calls` 设置项；L2 = 牛客「1 小时秒杀 agent 八股——容错性」+ `llm-master` 的 `agent_interview.md` | 不用录 |
| **「CLI / MCP 是不是 AI-Friendly」的判据** | **2026-11-14 首次采到一线出处**（招聘 Agent 二面「怎么判断一个 CLI / MCP 是 AI-Friendly 的？」+ `llm-master` 的 `harness_interview.md`），全库 0 命中（`AI-Friendly` / `AI Friendly` 均 0），**但 L0 取证入口受阻**——`anthropic.com/engineering/writing-tools-for-agents` 是 **JS 渲染页，curl 只能拿到 79KB 空壳、正文取不到**（见 SKILL.md 坑 78），MCP 规范里也**没有「AI-Friendly」这一术语** | **本轮不录**——拿不到官方原文就只能自拟判据。**下轮若拿到 MCP 官方工具设计最佳实践（或 `platform.claude.com` 下的等价原文）即可单独立题** |
| **SSE 断连、浏览器关闭后如何续传并避免重复**（八股容错性 #17，5 次） | **2026-11-14 首次采到一线出处**，全库「续传 / 断点续传」0 命中。**但本轮判定不录**：①`docs/02.html/04.webapi/01.communication.md` 的 `{#p0-sse}` 已覆盖 EventSource，文件分片续传另有 `{#p0-break-point-upload}`；②**本库 AI 学科明确推荐 Fetch + ReadableStream 而非原生 EventSource**（`02.ui-interaction.md` 开头即论证原生 EventSource 因仅支持 GET / 无法带 Authorization 与大 Payload 而退居次要），因此 **HTML 规范的 `Last-Event-ID` 重连机制不适用于本库推荐的实现路径**；③真正的 Agent 侧痛点（重连导致工具副作用重复执行）**已被 `{#p0-agent-retry-storm-backoff}` 的幂等键与 `{#p0-agent-state-recovery-resume}` 覆盖** | **不录**——若将来本库转向推荐原生 EventSource 或引入可断点续传的流式协议，再重新评估 |
| **GitHub Pages legacy 构建器阶段性失效（2026-11-05）** | `gh-pages` 推送成功、`deployment-meta.json` 的 `sourceCommit` 正确、产物锚点全部命中，但线上始终是上一版；Pages 构建每次 building 约 10~13 分钟后 `errored: "Page build failed."`（API 只给这一句，无日志）。**共 5 次连续失败**（2 次 push 触发、1 次重跑 `deploy.sh`、1 次 API 触发、1 次旧产物探针） | **与本轮内容无关**：把「上一次已知构建成功的产物」推上去同样 errored（挂更久，13.5 分钟）→ **平台侧 legacy 构建器阶段性失效**。排除项：无符号链接、无 100755、最大文件 19.7 MB、645 文件 / 81.8 MB、`.nojekyll` 在位、两次产物文件清单完全一致、远端镜像 28.57 MiB / clone 34 秒 | **不要**强推 / 删分支 / 改 `deploy.sh` 绕过；**把正确产物留在 `gh-pages`**（构建器一恢复即自动发布）；**敢于重试**——实测约 45 分钟后自行恢复，随后两次构建 `built` 成功、线上一次命中全部新锚点。升级到 GitHub Actions 属**口径变更，须用户拍板**。详见 SKILL.md 坑 66 |
| **跨模型工具兼容层**（同一套工具 schema 在不同厂商模型上的参数风格适配层） | 2026-11-30 采到一线问法（牛客「工具调用在多模型间怎么兼容？」类），但**全库无 L0**：Claude / OpenAI / Gemini 三家的 function-calling schema 差异**没有任何一家官方文档把它归总成「兼容层」** | **本轮不录**——拿不到官方原文就只能自拟分层，违反「L0 取证」纪律。**留待官方出「tool compatibility」类指南再录** |
| **Agent 在线自诊断**（Agent 运行时自己发现「我卡住了 / 我在重复 / 我该求助」） | 2026-11-30 采到一线问法，但**缺 L0**：Claude Code 的 `/doctor` 查的是**配置冲突**（本轮已录），不是**运行时自诊断**；无官方「runtime self-diagnosis」条目 | **本轮不录**——与已录的「Skill 冲突审计」是两件事，硬凑会争同一考点 |
| **Ontology / Action 建模**（把领域概念与可执行动作建成同一套本体） | 2026-11-30 采到一线问法（企业内部 Agent 平台语境），但**全库无 L0**，且术语在公开语料里**语义不统一**（不同厂商定义不同） | **本轮不录**——**企业内部术语 + 无 L0**双重不满足，等出现可引用的公开规范再评估 |
| **Claude Code 与 DSH / Pi 等工具的元能力对比** | 2026-11-30 有对比型问法，但**对比对象本身没有官方入口**（无对应官方文档/仓库），无法取证 | **不录**——**对比题必须双方都有 L0**，否则只能写印象 |
| **牛客 `724b6bc0…`（恒生电子 Graph Engineering 面经）** | 2026-11-30 抓取仅得 **245 字节**正文（骨架页），**题面只能取自搜索页预览** | **本轮已按预览取题面并录题**（Graph Engineering 一题），但**该帖正文未核**；下一轮若抓到全文，**回头核对题面** |
| **L2 题库仓已枯竭** | `interview-question` 最后提交 **2025-09-07**、`front-end-interview-handbook` 最后提交 **2026-10-05**；本轮刷新后**无新增** | **不必再当主通道轮询**——保留克隆但只当「偶尔有新提交才看」的旁路；主力仍是牛客搜索页 + `llm-master` |
| **语料池 `mianjing.json` 已枯竭** | 最后更新 **2026-11-19**，416 条 / 16 个 distinct post id，**全部已开采 → 差集恒为空** | **不要**把「差集为空」写成「无新帖」（SKILL.md 坑 64）——必须分三条通道分别陈述；**差集为空只说明这个池子停了，不说明全网没新题** |
| **「Agent 在线自诊断 / 自助根因分析」**（故障库不完善时让 Agent 自己调工具排查；Agent 只定位到表层原因怎么深挖根因） | **2026-11-05 首次采到一线出处**（携程 agent 二面 #9/#10），但与既有 `{#p1-agent-failure-attribution-small-model}`（**离线**人工归因：模型能力 / 上下文污染 / 任务粒度 / 工具可靠性四分解）边界有争议——**在线自诊断**那一层值得单开 | **本轮不录**——「在线让 Agent 自诊断」缺 L0 依据（论文或官方实践），只有面经题面。**下轮若再遇同主题面经且能找到 L0，可单独立题并与既有归因题划清「离线 vs 在线」边界** |
| **牛客 `b5bebf6b0a5246cbaca0418496ad5a2d`（施耐德电气 AI 智能体开发）** | 2026-12-01 抓到全文（12 问），含两个一线考点：① **主流 coding agent 元工具（read / edit / bash）的实现差异**（追问「拍快照比较 diff 为什么不比较原文的 hash」、Codex 比较的是哈希）；② **远程沙箱 vs 本地沙箱的取舍**（追问「为什么不把 loop 整个都放在远端」） | **本轮未录**——① 与既有 `{#p1-dedicated-tool-contract-vs-universal-shell}`（讲专用工具 vs 万能 Shell 的契约分层）**同域**，且题面点名的 **DSH / Pi 无官方文档入口**（比照本表「对比题必须双方都有 L0」的先例）；② 属通用工程选型，**不是 AI 考点**。**若将来拿到 DSH / Pi 的官方仓库或文档，可回头评估** |
| **牛客 `00e141b2882d475f9e2cef913e3b9f62`（杭州滴滴）** | 2026-12-01 抓到（搜索页预览 + 全文），题面含 **harness 1.8 升级废弃分段锁**、**ES 能否存向量**、**知识从发布到向量库的整体链路** | **本轮未录**——前两项属通用后端八股 / 已被既有 `{#p1-vector-index-hnsw-vamana-diskann}` 覆盖；第三项**已被既有 `{#p0-rag-doc-parse-index-pipeline}` 完整论证**（五段入库流水线） |
| **牛客 `c478feeef29340caac7b8c44d5a6c5e4`（知识科技 数据平台 二面）** | 2026-12-01 搜索页预览命中，题面含「**变更节点导致下游输出分化，如何排查？**」「**AI Agent 研发效能体系的具体形态？**」 | **本轮未录**——前者与既有 `{#p0-multi-agent-stability-evaluation}`（轨迹分叉定位漂移源）**同域且被完整论证**；后者属**工程管理 / 效能度量**，不是技术面试题库该收的形态 |
| **「嵌入模型的非对称编码」已录但上游检索技巧仍空缺** | `{#p1-short-query-long-chunk-asymmetric-embedding}` 已录（2026-12-01），覆盖 **s2p 任务与 query 侧指令前缀**；**但「query 改写 / HyDE / Step-back」等查询侧技巧仍未录** | **维持不录**——与既有 `{#p0-rag-recall-quality-rerank}`（召回后如何改善）相邻，另立会争同一考点；**留作该题追问扩展**（与本表既有「HyDE / Step-back」条目的处置一致） |
| 「Hub 里 44 个未逐个核的公司分节」 | Agent Interview Hub 主站含 15+ 家公司的「面试题与面经」分节，本轮只开了 6 个 section | **下一轮继续开**——这是目前体量最大、最容易出题的 L2 源；开过的 section 见上方表格，不要重复 |
| 中文题的覆盖度打分 | 按空白切词会让中文整句变成单 token，**所有中文题覆盖率塌到 0.1 以下** | 用 **CJK 2-gram** 切词（SKILL.md 坑 35），语料仍只扫「标题 + slug」 |
| 写中文正文可能产生 U+FFFD | 文件能渲染、lint 与构建全绿，**只有肉眼能看出某字变成替换字符**；2026-10-22 在 `origin/main` 里发现存量 1 处 | 写完必扫全库替换字符（SKILL.md 坑 33），本轮已修掉存量 |
| `mianjing.json` 的 `company` 字段看不出信源层级 | 容易把 L3 聚合站题面当真题录入 | 读 `source_url`：`github.com` / `raw.githubusercontent.com` / `*.github.io` = L2 可用；`developer.aliyun.com` / `developer.cloud.tencent.cn` / `gitcode.csdn.net` = **L3 只作线索** |
| 「Agent 工具调用链路的凭据与授权边界」（Key 泄露、敏感信息暴露、token 透传、跨用户越权） | **2026-11-10 已录**：新题 `{#p1-agent-credential-isolation-tool-authz}`；L0 = MCP 2026-07-28 授权规范（STDIO 从环境变量取凭据 / audience 绑定 / 禁止 token 透传 / 混淆代理）+ MCP 安全最佳实践（Scope Minimization）+ OWASP LLM02 / LLM06；L2 = `llm-master` 字节四面 21 题解析 + 启云方 2026-10-30 牛客面经（#45 权限风险、#53 生产可用 Agent 的安全设计） | 不用录 |
| 「幻觉的检测与度量」（事实性 vs 忠实性、原子事实判定、专用检测模型） | **2026-11-10 已录**：新题 `{#p1-hallucination-detection-faithfulness-metrics}`；L0 = AlignScore / FActScore / RARR / 幻觉综述；L2 = 启云方与腾讯内容安全面经、外企「忠实度与覆盖度」面经 | 不用录 |
| 「生成模型评测（多样性 vs 准确性、FID / CLIP Score / 人类偏好）」 | **2026-11-10 已录**：新题 `{#p1-generative-model-eval-diversity-fidelity}`；L0 = FID / FID 无偏性 / Rethinking FID / CLIPScore / 生成侧 P&R / ImageReward / VQAScore；L2 = `llm-master` 字节四面 21 题解析 | 不用录 |
| 「多 Agent 互相确认的死锁」（A 发消息要 B 确认，B 同时发消息要 A 确认） | **2026-11-10 第三次复核**：L2 出处仍只有 1 条（`nowcoder.com/feed/main/detail/2b4b7cf9b1ab45e58a60794d7d92cc68`），缺多源印证；且与既有 `{#p1-multi-agent-handoff-message-contract}` 的授权边界相邻 | **不录**——等第二条独立 L2 出处再开 |
| 「知识库入库的数据质量门禁」（重复文档、近重复检测、时效性判定、同一事实的表述冲突、人工审核闸门） | **2026-11-10 判定为相邻**：既有 `{#p0-rag-doc-parse-index-pipeline}` 已覆盖五段流水线、清洗阶段（页眉页脚 / 断行）、内容指纹与增量更新；本候选的增量只有「准入前的重复 / 时效 / 冲突判定」，考点密度不足以单独立题 | **不录**——留作该题追问扩展 |
| 「Agent 在线自诊断 / 自助根因分析」 | **2026-11-10 第三次复核仍无 L0 依据**（只有面经题面，无论文或官方实践），与既有 `{#p1-agent-failure-attribution-small-model}` 的「离线人工归因」边界未划清 | **不录** |
| 「跨模型工具调用 / 结构化输出的兼容层」（同一套工具定义在 DeepSeek / Qwen / Anthropic 上的 schema 严格性、并行 `tool_calls`、参数类型强制差异，以及如何在自家框架里做一层归一化适配 + 契约测试） | **2026-11-11 首次采到一线出处**（成都小厂 agent 面经 #10），**全库 0 命中**（`工具调用 差异`、`结构化输出 差异` 均 0；AI 学科内的 `DeepSeek` / `Qwen` 命中都与本题无关） | **本轮不录——缺 L0**：三家官方 API 文档需逐条核（schema 子集支持、`tool_choice` 形态、并行调用上限、参数类型强制的失败表现），没核完就出题等于自拟行为。**下轮补齐 L0 后可单独立题**（**2026-11-20 第四次复核仍缺 L0，继续 defer**；本轮新录的「既有接口工具化的 MCP 工具契约」是**封装层设计**，与本题的**跨模型 schema 差异**不是同一层，不要混为一谈） |
| `llm-master` 目录剩余文件（`harness_interview.md` 37KB、`multi_agent_communication_interview.md` 24KB、`production_agent_architecture_harness_org_talent.md` 27KB、`agent_harness_observability_interview.md` 28KB、`spec_driven_development_interview.md` 26KB 等） | **2026-11-11 已下载 26 个文件但只精读 7 个**，这批尚未逐题过覆盖判定 | **下轮继续开采**——按 `size` 降序，优先最厚的；注意这批是「文章体」，问句在引号块与「面试官问：」行里（SKILL.md 坑 72） |
| 牛客搜索页 `page` 参数可能失效 | 2026-11-10 实测同一关键词的 p1 与 p2 返回**完全相同的 id 集合** | 见 SKILL.md 坑 67——**换关键词，不翻页**；并用字节数 < 20000 过滤频控骨架页 |
| `pnpm install` 因 npm 镜像滞后失败 | 当天工作区装不上依赖，门禁与构建无法进行 | **先诊断再动手**：官方源有、镜像没有 → 镜像滞后 → 优先**复用长期主工作区的 `node_modules`（符号链接）**，兜底换 `--registry=https://registry.npmjs.org`（慢）。见 SKILL.md 坑 71 |
| `web_search` 偶发 `MATRIX_TOOL_REQUEST_FAILED` | 检索通道不可用 | 改 `web_fetch` / `curl` 直接取官方页（arXiv abs 页、ACL Anthology 页） |
| `blog.webassembly.org` SSL 握手失败 | 取不到 Wasm 3.0 官方公告原文 | 改用 `webassembly.github.io/spec/` 的 All Versions 段 |
| Vite「10-30x faster」「full plugin compatibility」无第三方复现 | 性能宣称不可作事实 | 写成「官方声称」 |
| Rspack「Webpack Compatible」无第三方独立验证 | 兼容性宣称不可作事实 | 附官方兼容性矩阵中的 "Partially compatible" 条目 |
| Vue Vapor 是否已进 alpha 通道未核实 | 只能说「未进主线」 | 跟踪 `vapor-alpha-branch` |
| Vue 3.6 路线图未核实 | 只能说「3.6 不存在于 changelog」 | 查 Vue 官方 roadmap |
| `reactjs/rfcs` 停更 | 无法证明 React 团队流程性结论 | 只做「已合入 RFC 文本止于 0227」的直接断言 |
| 「Agent 出事故，责任算谁的？」（Agent 行为的事后追责与治理机制） | **2026-11-15 首次采到一线出处**（`llm-master` 的 `production_agent_architecture_harness_org_talent.md` 追问四），全库 `追责` / `责任归属` **0 命中** | **本轮不录**——**缺 L0 依据**（没有论文或官方实践把「责任归属 / 治理」讲透），且与既有 `{#p0-agent-hitl-guardrail}` / `{#p1-agent-credential-isolation-tool-authz}` 同族。**下轮若拿到有出处的治理 / 审计材料即可单独立题** |
| 「基模能力变强后，垂类 SFT / RL 的边际价值是否被抹平」 | **2026-11-15 采到一线出处**（`llm-master` 的 `finetuning_sft_rlhf_interview.md`），全库 `垂类` / `边际价值` **0 命中** | **不另立题**——与既有 `{#p1-finetune-vs-rag-vs-prompt}`（微调 vs RAG vs prompt 的场景取舍）**同域**，属更锐的一层而非新对象。**建议作该题的追问扩展** |
| 「知识库增量更新：哪些 chunk 失效、跨文件引用怎么同步」 | RAG 八股 #6（**12 篇频次**）+ `llm-master` 的 `rag_hardest_parts_interview.md`；既有 `{#p0-rag-doc-parse-index-pipeline}` 已含「内容指纹与增量更新」 | **不另立题**——**同域**，属既有题的追问扩展 |
| 「主流 coding agent 的元工具（Read / Edit / Bash）设计差异对比」（Claude Code / Codex / DSH / Pi） | **2026-11-15 采到一线出处**（牛客 `0d7eda07a0e74cac81e83d9e5554b9b8` 附带的「窝真的是个彩笔」面经 + `llm-master` 的 `claude_code_deep_dive.md`） | **本轮不录**——`DSH` / `Pi` **没有可核的官方文档入口**，L0 不足；且 Claude Code 侧的四层工具已被 `{#p1-code-retrieval-vs-vector-rag}` 覆盖。**下轮若能定位各家的官方文档再评估** |
| 「多模态 RAG 的向量化与检索：文本检索图片/视频、图片检索图片/视频、跨模态同库干扰、大文件/长视频切分、LLM 生成图片描述做图像检索的失真」 | **2026-11-26 采到一线出处**（牛客 `eccda50b085b44b0852c580c68a871b9` 途游 Agent 二面 #6~#9），全库 `图文检索` / `图片描述` **0 命中** | **本轮不录**——`{#p1-vlm-modal-alignment-clip-llava}` 已含「多模态 RAG 里『用哪套向量做召回』与『模型能不能看懂图』是两件事」一节，覆盖了模型侧；**但检索侧的跨模态同库干扰与切片策略确实没覆盖**。**缺 L0 依据**（跨模态向量空间的度量一致性、异构向量混索引的工程处置都还没核）→ **下轮补到 L0 再评估** |
| 「IVF 倒排索引的 `nprobe` / `nlist` 参数怎么配，百万级数据量怎么选」 | 牛客 `eccda50b085b44b0852c580c68a871b9` #15/#16 | **不另立题**——`{#p1-vector-index-hnsw-vamana-diskann}` 已含「倒排类（IVF 系）」与「桶边界处召回会掉」，只是没讲参数调优；**属该题的追问扩展** |
| 「vLLM 的 chunked batching / chunked prefill、GEMM 与 GEMV 的区别、分布式部署如何解决 IO bound」 | 牛客 `457067bffbfe47998e9c70ef626acdcc`（京东大模型推理算法一面二面，**正文本轮抓取未抽取到，题面取自搜索页预览**）；全库 `chunked` **0 命中** | **本轮不录**——`{#p1-vllm-paged-attention-batching}` 已覆盖 PagedAttention 与 Continuous Batching，**chunked batching 是更锐的同一族**；且**缺 L0**（未核 vLLM 官方对 chunked prefill 的口径）→ **建议作 vLLM 题的追问扩展，下轮补 L0** |
| 「多轮对话 Agent 的 Prompt 拼装顺序」 | 牛客 `61346587b71949c6a56be58698e987fd`（阿里千问 Agent 开发二面 #11） | **不另立题**——与既有 `{#p0-prompt-caching-kv-cache-optimization}`（静态与动态上下文编排）**同域**，属同一层的更细表述；**建议作该题的追问扩展** |
| 「主 Agent 该把多少上下文交给子 Agent」 | 牛客 `1bee89abbd3d4e3fbf0fe535f0a8ff91`（OPPO agent 一面 11.3） | **不另立题**——`{#p0-agent-extension-mechanisms}` 已讲 Subagent「独立上下文 + 只回传高密度的结构化总结」并有追问 1（上下文腐化），**「传什么 / 成本模型 / 选择准则」是该题更深一层** → **建议作追问扩展** |
| 「多 Agent 通信的结果如何做到『明确且可验证』、如何消除自然语言的不确定性」 | 牛客 `3c305b0c1565458ba05c9906322f5327`（阿里国际 业务 agent 一面） | **不另立题**——`{#p1-multi-agent-handoff-message-contract}` 已含「接收方如何检查」与授权不可转授，**同域** → 建议作该题追问扩展 |
| 「混合检索是并行检索还是有先后顺序；多路召回分数怎么融合」 | 牛客 `71da2b6d8a7b481bb1fa7eacd075281f`（字节一面 #2/#12/#13），全文已抓 | **不另立题**——`{#p0-rag-recall-quality-rerank}` 已含「向量 + BM25 混合召回」与「RRF 融合」，**同域**；「并行 vs 串行（先粗筛再精排）」是该题**更锐的一层** → 建议作该题追问扩展 |
| 「Agent Loop 的收敛与停止条件（无进展检测 / 失败预算 / 步数上限）」 | 牛客 `1a1b6af64ee440ffb7919636cacd803a`（网易有道 agent 凉经「workerflow 和 agent 的区别」）+ `llm-master` 的 `loop_engineering_interview.md`（23KB，本轮已下载） | **不另立题**——`{#p0-agent-model-harness-equation}` 的执行循环与停止条件一节已写「步数预算 + 指纹去重 + 无进展检测」；**同域** → 建议作该题追问扩展 |
| 「当前用户输入与历史记忆冲突时以哪个为准」 | 牛客 `122d1a985de74181b71126282b95c690`（Agent 面试题自己总结版 #52）；同帖另有 #47 记忆四层、#51 偏好抽取 | **不另立题**——`{#p1-agent-memory-persistence-layers}` 与 `{#p1-rag-parametric-knowledge-conflict}` 分别覆盖「记忆分层」与「知识冲突消解」，**同域** → 建议作追问扩展 |
| 「Vibe Coding / AI 增强开发流程（openspec / superpowers / gstack 之类工作流）」 | `llm-master` 的 `vibe_coding_backup_engineering.md`（14KB）+ `ai_enhanced_development_openspec_superpowers_gstack.md`（19KB），本轮已下载未成题 | **不另立题**——`{#p0-spec-driven-development}`（规约驱动工程体系）已覆盖该层的核心，**同域** → 建议作该题追问扩展 |
| **RAG 文档级访问控制 / 权限感知检索**（检索期按身份硬过滤、多租户隔离粒度、PII 入库前脱敏） | **2026-12-02 首次采到一线出处**（`llm-master` 的 `company/20261015alibaba_qianwen_rag_interview.md` FAQ「私人RAG项目一定要做访问控制吗？」+ 牛客 80 问帖「按身份过滤文档」）；AI 学科内 `访问控制` / `文档权限` / `身份过滤` / `行级安全` / `RLS` 均 **0 命中**，`越权召回` 的 5 处命中**全部是记忆的命名空间/作用域**（`{#p0-agent-memory-privacy-boundary}` / `{#p1-agent-memory-persistence-layers}`），**不是知识库文档 ACL** | **2026-12-02 已录**：新题 `{#p1-rag-permission-aware-retrieval-access-control}`；L0 = OWASP LLM08:2025（permission-aware 向量库、逻辑与访问分区、multi-tenant 泄露 Scenario #2）+ Qdrant 三档多租户（独立分片 / payload 分区 / 分档混合）+ Weaviate 每租户独立分片 + PostgreSQL 行级安全（default-deny、owner 不受策略约束） | 不用录 |
| **代码 Agent 补丁的 base commit 锚定与三方合并**（打补丁后目标分支又前进怎么办） | **2026-12-02 首次采到一线出处**（牛客 `927647760927424512` 字节 AI全栈(物流) 秋招一面：「Agent 补丁生成 → 记录 base commit → 获取目标分支最新版本 → 三方合并 → 依赖影响分析 → 增量测试 → 全量门禁」）；AI 学科内 `三方合并` / `base commit` / `merge-base` / `增量测试` / `rebase` 均 **0 命中** | **2026-12-02 已录**：新题 `{#p1-coding-agent-patch-base-commit-merge}`；L0 = Claude Code 官方 `tools-reference.md` 的 Edit 工具契约（精确替换 / Read-before-edit 且 `PARTIAL view` 不算 / Match / Uniqueness / 文件读后被改动时按当前内容匹配但提示重读）+ `git apply --3way` 的前提（补丁记录 blob 身份且本地可取）+ `git merge-base`（最佳公共祖先、可能多个 merge base） | 不用录 |
| **蒸馏的教师/学生上下文错配与 OPSD**（教师看完整上下文采样、学生用压缩上下文训练） | **2026-12-04 首次采到一线出处**（牛客 `c46b16d3177a446fa0b04e19dfc2eb6c` 腾讯大模型算法岗一二面：「教师模型用完整上下文采样，学生 SFT 训练使用压缩后的上下文，会产生什么隐患，怎么修复？」「用强闭源模型蒸馏小模型，怎么保证教师输出轨迹具备可学习性，谈谈你对 OPSD 的理解？」）；AI 学科内 `OPSD` / `on-policy` / `特权` 均 **0 命中**，`教师` 唯一 1 处命中是「持续学习把旧模型当教师」的无关语境 | **2026-12-04 已录**：新题 `{#p1-distillation-teacher-student-context-mismatch}`；L0 = arXiv 2605.18141（OPSD 综述）/ 2606.11559（HINT，完整演示让 Agent 比未训练更差）/ 2607.10805（Thinking Collapse，epistemic token 密度）/ 2609.38360（SCOUT，轨迹对学生 on-policy、对教师 off-policy）/ 2611.19273（B-OPSD，问题简报替代 ground-truth）/ 2602.12275（OPCD，反向 KL）/ 2608.06296（U-OPSD，纯自蒸馏） | 不用录 |
| **无人值守下的自动验收与效果归因**（不依赖人工审核怎么保证可靠；怎么证明改动真的有贡献） | **2026-12-04 首次采到一线出处**（`llm-master` 的 `company/20261015meituan_agent_campus_interview.md` 美团 AI-Agent 开发秋招一面 14 问的第 7 问与第 14 问；牛客 `952644146785734656` 小红书 Agent 研发「Agent 离线评测和在线评测有什么区别？为什么离线分数很高，上线后还是不好用？」；牛客 `955052079385477120` 字节抖音电商 AI Agent 开发一面「三级 Agent 是否必要，编排层为什么也要用 Agent？」）；AI 学科内 `错误放行` / `影子` / `故障注入` / `对照组` 均 **0 命中** | **2026-12-04 已录**：两道新题 `{#p1-agent-unattended-auto-acceptance-gate}`（错误放行率 vs 自动处理覆盖率）与 `{#p1-agent-change-impact-ablation-evidence}`（双臂对照 + Δ + 消融）；L0 = Claude Code 官方 `plugins/plugin-evals.md`（with/without 双臂、Δ、每用例默认跑三次、grader 的两臂排除规则、Δ 不改退出码、CI 须 pin 两个模型、partial 与 skippedPaidGraders 不进趋势图）+ `memory.md`（规则与记忆只是上下文不是强制配置，要拦动作须用 PreToolUse hook）+ `approvals-setup.md`（observe mode → enforce 的渐进放量） | 不用录 |
| **隐式负反馈信号**（重新生成次数、大段手动改写、中途关闭页面、绕过 AI 转人工 → 绑定 TraceID 作为质量信号） | **2026-12-04 采到一线问法**（牛客 `957044364578979840`「28 届必看！Agent 项目做到哪步才算完整？」：「连续点了好几次『重新生成』、把 AI 生成的内容大段手动改写后才提交、跑到一半直接关页面、或者直接绕过 AI 转人工——这些全是极强的负反馈信号，系统自动捕获并绑定到对应 TraceID 上」）；AI 学科内 `隐式反馈` / `负反馈` / `TraceID` 均 **0 命中** | **本轮不录**——**缺 L0**：这些行为信号的**语义分级与误判成本**（「重新生成」不等于失败、可能是措辞不满意；「中途关页」可能是长任务正常切走）在公开一手文档里没有统一口径，自拟一套分级就是虚构；且与既有 `{#p0-eval-badcase-feedback-loop}` 的**采集源**（点踩 / 工具报错 / 未完成 / 人工介入）**同域**，只差一层语义解释。**留待拿到官方口径再评估** | 不录 |
| **记忆写入的准入判断与错误写入的回滚**（语义匹配对了也不代表有权替换；匹配错了怎么恢复、已引用它的产物怎么办） | **2026-12-04 采到一线问法**（`llm-master` 美团校招第 5 问「记忆更新时怎么保证语义匹配的准确性？匹配错了怎么处理？」）；`误覆盖` **0 命中** | **本轮不录**——与既有 `{#p1-agent-memory-persistence-layers}` **同域且已被完整论证**（该题已含「提取要有门槛（去重归一 → 准入分级）」「冲突更新不能静默覆盖（时间戳 / 显式声明 / 来源权威度裁决 + 变更留痕）」「可追溯与可撤销」）→ 属**另一个层而非另一个对象**，按坑 74 应作该题的追问扩展而非另立一题；`{#p0-agent-memory-privacy-boundary}` 亦已覆盖写入准入的隐私维度 | 不录 |
| **审核 Agent 与生成 Agent 同源盲点**（两边用同一个模型，错误不独立，怎么发现） | **2026-12-05 首次采到一线出处**（牛客 `3df8a071701941d484e5a01a1b358655` 腾讯 agent 开发一面第 10 问「审核 Agent 与生成 Agent 使用同一个模型，如何识别二者可能存在的共同盲点？」；牛客 `937314680270` 字节抖音电商「用另一个 Agent 评估结果，但评估 Agent 本身也有幻觉，怎么办？」）；AI 学科内 `同源盲点` / `共同盲点` / `相关性错误` / `correlated` 均 **0 命中** | **2026-12-05 已录**：新题 `{#p1-agent-reviewer-generator-shared-blindspot}`；L0 = arXiv:2503.13657（Why Do Multi-Agent LLM Systems Fail?，验证环节失败占主导）+ arXiv:2404.13076（LLM Evaluators Recognize and Favor Their Own Generations）+ Claude Code 官方 Code Review（零发现不等于代码无误） | 不用录 |
| **合规红线的确定性拦截**（为什么用关键词/规则拦，而不是写进提示词让模型识别） | **2026-12-05 首次采到一线出处**（牛客 `36f96f0e0ff249e2b8025cbe9b19927d` 快商通一面第 4 问「为什么合规红线要用关键词拦截而不是写提示词让大模型识别」；牛客 `928024952589025280` Agent 面试题汇总第 4 问「什么是 AI 护栏技术？生产环境中如何使用？」——后者明写「护栏不能只靠一个系统提示词……支付、删除、发布等操作必须由确定性程序控制」）；AI 学科内 `关键词拦截` / `黑名单` / `规则前置` / `分层拦截` 均 **0 命中** | **2026-12-05 已录**：新题 `{#p1-agent-compliance-redline-deterministic-guard}`；L0 = Claude Code 官方 `hooks.md`（`PreToolUse` 的 `permissionDecision: allow/deny/ask/defer` + `permissionDecisionReason`，宿主脚本返回 `deny` 阻断，判定权在宿主而非模型）+ OWASP LLM01 / LLM06 | 不用录 |
| **多 Agent 委派深度上限与环检测**（防止任务在 Agent 之间来回踢） | **2026-12-05 首次采到一线出处**（牛客 `928024952589025280`「多 Agent 系统还要限制委派深度，防止 Agent 相互转交任务」；牛客 `916878000094` agent 面经-工作流编排与多 Agent 问答 Q17「怎样避免 Agent 之间循环委派或死锁？」——答案含「任务图做环检测 / 每个 task_id 记录委派历史和最大深度 / 禁止把同一目标原样退回上游」）；AI 学科内 `委派深度` / `递归委派` / `最大深度` / `层级上限` 均 **0 命中** | **2026-12-05 已录**：新题 `{#p1-multi-agent-delegation-depth-cycle-guard}`；L0 = Claude Code 官方 `sub-agents.md`（默认最多三层嵌套、到上限收回 `Agent` 工具、按角色用 `tools` / `disallowedTools` 关闭嵌套） | 不用录 |
| **Agent 灰度发布与版本切流**（新版本怎么小流量上线、出问题怎么回滚） | **2026-12-05 仅见于搜索页预览**（牛客 `939625784929538048` 京东 AI Agent 开发一面「你怎么做Agent的灰度发布？怎么保证新版本不出问题？」——该帖 `content` 字段被作者截断在 921 字符，预览与正文截断位置不同，见坑 123）；AI 学科内 `灰度发布` / `canary` / `金丝雀` / `影子流量` 均 **0 命中** | **本轮不录**——**缺 L0**：Claude Code 官方 `approvals-setup.md` 的 observe → enforce 是**权限策略**的渐进放量、`plugins/publish.md` 的 pre-release checklist 是**发布流程**检查项，二者都不是「Agent 版本按流量切分 + 自动回滚」这套机制的官方口径；**拿不到一手依据就自拟一套切流方案即虚构**。留待官方出灰度/切流类指南再评估 | 不录 |
| **多 Agent 结果冲突的仲裁**（搜索 Agent 说 $99、分析 Agent 说 $79，听谁的） | **2026-12-05 采到一线问法**（`llm-master` 的 `multi_agent_communication_interview.md` 正文型文章体）；AI 学科内 `结论冲突` / `结果冲突` / `以谁为准` 均 **0 命中** | **本轮不录**——既有 `{#p0-multi-agent-conflict-resolution}` 的**输出冲突**一节已完整论证「**证据优先 + 仲裁**，每个结论必须携带可回溯证据，仲裁者在证据上判优，绝不能『最后写入者胜』或『多数票』了事」→ 属**另一个层而非另一个对象**，按坑 74 应作该题追问扩展 | 不录 |

---

## 五、克隆的真题仓的「零覆盖区」（2026-10-20 实测，勿重复挖）

下列主题在 11 个题库仓中**题面命中为 0**，只能靠牛客 / zencareer 面经或自拟：

- **Electron**（进程模型、崩溃恢复、内存）：0 题
- **RN 新架构**（JSI / Fabric / TurboModule）：仅 2023 年旧题
- **小程序 setData 序列化瓶颈 / Skyline**：仅「为什么有两个线程」等旧题
- **Vite / Rolldown / Rspack / Biome / 构建缓存**：0 题（工具仓是文档不是题库）
- **Core Web Vitals / INP / LoAF / 长任务**：0 题（仅 FCP/LCP/TTFB/FID/TTI/CLS/TBT 释义题）
- **AI / Agent / LLM 全部**：0 题（**只有牛客与 zencareer 面经有 2026 信号**）

> 这条结论本身就是本技能存在的理由：**只靠克隆仓库，永远补不上 2026 的新考点。**
>
> **2026-10-23 补充**：牛客 post id 这条线索**已彻底用尽**（15 个 id 全部开采过），本轮改用 **`zchary1106.github.io/agent-interview-hub/question-signals.html`（L2 面经信号站）** 的 12 条信号选题——该站每条信号带**独立来源数、公司、轮次、回答骨架、评估要点**，可直接当 L2 出处。**但信号数不等于可出题数**：12 条里 9 条已被既有题覆盖，只有 #2（记忆分层）与 #9（链路延迟与成本）能出题（明细见 SKILL.md 坑 40）。> 
> 下轮的选题建议：①牛客上**新增**的面经帖（`mianjing.json` 本身不再更新，需另行发现）；②镜像仓的新提交（连续两天从公开克隆仓挖到 0 道可用新题）；③信号站新增信号。**不要重复开采已记录的帖 id。**
> **2026-10-22 补充**：连续两天从「公开克隆仓」挖到 0 道可用新题，而从**牛客未开采帖**一次挖到 6 道——**真题增量必须走面经帖，不能走题库仓**。配套发现「帖 id 差集」法（坑 34）比主题探针更快定位未读原文。
>
> **2026-10-24 更正（重要）**：上面那句「post id 线索**已彻底用尽**（15 个 id 全部开采过）」**是错的**。重算差集：`mianjing.json` 实际只有 **14 个** distinct id，而当时 `sources.md` 只记录了 **11 个**，剩下 **3 个从未开采**——
> · `470262180567400448`（金山办公前端二面，**72 次引用，是语料池里引用最多的一个**）
> · `c1e2eb280ad3496cb7886cd1bf75c80d`（金山办公前端一面，20 次）
> · `b234d314e00548f8883782b51c362c04`（金山办公 HR 面，20 次）
>
> 逐帖核完后结论是：**这 3 个帖对 AI 模块零价值**——全是**前端通用 + 行为/HR 题**（虚拟列表、回流重绘、Vuex vs EventBus、闭包内存泄漏、「为什么选择学习前端」），经全库查证均已被 `docs/01.js`、`docs/02.html`、`docs/05.02.vue` 等前端学科覆盖，且行为题按坑 5 本就不算缺口。**但上一轮「彻底用尽」的判断本身不成立**——教训见 SKILL.md 坑 46。
>
> **本轮真正的新矿是 Agent Interview Hub 主站**：`question-signals.html` 只是该站 12 条信号的极小子集，**主站 `index.html` 有 50 个 section、715 条编号条目、约 500 组带答案的 Q&A**。2026-10-24 单站开出 **7 道**新题（GraphRAG / 投机解码 / GQA / MoE / Scaling Law / 提示注入 / Reflexion）。**下一轮的选题建议**：①继续挖 Agent Interview Hub 主站未覆盖的 section（本轮已开 6 个 section，仍有 44 个含「面试题与面经」的公司分节未逐个核）；②牛客上**新增**的面经帖；③镜像仓新提交。**不要重复开采已记录的帖 id，也不要重复开采 Hub 已开过的 section。**
>
> **2026-10-25 开采记录（Hub 主站第二轮）**：本轮从 Hub 主站再开 **13 个 section**（累计 19/50），出题 **6 道**——架构范式三分类、涌现能力的度量假象、灾难性遗忘（EWC / LwF / 重放）、SFT 数据集工程、Pre-norm + RMSNorm、SSM/Mamba 与 Transformer 的取舍。
> - **提取格式是本轮最大坑（SKILL.md 坑 48）**：通用知识分节用 `1. 问题`，**公司分节用 `Q:` / `Q1:`**，只按 `N.` 提取会**静默丢掉所有公司分节**（195 条 vs 491 条）。修好后逐个分节打印命中条数，0 条分节人工看格式。
> - **仍未开采的 section（31 个，其中 AI 相关约 20 个）**：
>   - **`腾讯-面试题与面经`（28 条 Q&A）与 `百度-面试题与面经`（27 条 Q&A）——本轮未开，是当前最肥的剩余矿脉**；
>   - `美团-面试题与面经`、`快手-面试题与面经`、`蚂蚁集团-面试题与面经`、`华为-面试题与面经`（提取命中 0，需按坑 48 查格式后再判定是否真为空）；
>   - `通用知识-LangChain与LangGraph深度解析`、`通用知识-八股文题库-DataWhale开源`、`通用知识-技术知识点汇总`、`通用知识-其他公司面经-快手携程等`；
>   - `项目实战-*`（RAG 知识问答 / 多 Agent 协作 / 生产级 Agent 应用，命中 4~6 条且**均无参考答案**，只有需求描述，适合当「真实情境」素材不适合直接出题）；
>   - `* -真实面经-牛客实录`（字节 / 阿里 / 小红书）：**只有问题、无答案**，且篇幅很短（字节仅 1486 字符 / 4 问），其中「LoRA 效果不佳怎么办」「RAG+MCP 怎么做的」等可当**考点线索**，答案仍须靠 L0 核验补齐；
>   - `* -岗位要求`、`学习路线图`、前端专题系列：与本模块（AI 工程与前端）不匹配，**不必开采**。
> - **覆盖判定必须 grep 复核（SKILL.md 坑 49）**：CJK 2-gram 排序会把**已覆盖**的 GraphRAG Local/Global、vLLM PagedAttention 误列为候选（得分 0.30~0.33）；同时 `EWC`/`LwF` 的 grep 命中全是 `newConfig`/`callWebViewCallback` 子串误命中——**排序用 2-gram，判定用 grep**。
> - **下一轮选题建议**：①**先开 `腾讯-面试题与面经` 与 `百度-面试题与面经` 这两个大 section**；②再按坑 48 修好格式后重扫剩余公司分节；③牛客上**新增**面经帖（`mianjing.json` 的 14 个 id 已全部开采，勿重复）；④镜像仓新提交。

> **2026-10-26 开采记录（Hub 主站第三轮：全站 47 个 section 全量开采）**：本轮修好提取器后把 Hub 主站**全部 47 个 section 一次性开采完**（累计 1165 组带答案 Q&A），出题 **6 道**——**FlashAttention 的 IO 感知**、**KV Cache 压缩（量化 / 驱逐 / 低秩）**、**向量索引结构（HNSW 分层图 vs DiskANN 的 SSD 方案）**、**GRPO 如何省掉 PPO 的 critic**、**LLaMA 1/2/3 代际基线**、**语义缓存的阈值与误命中**。
> - **提取格式是本轮最大坑（SKILL.md 坑 53 / 54）**：
>   - 上一轮记的「公司分节用 `Q:` / `Q1:`」**只覆盖了一部分**。本轮实测还有两类分节提取结果为 **0**——华为 / 蚂蚁 / 腾讯「真实面经-网络实录」用 **`N、`** 编号；美团 / 快手「面试题与面经」用**裸问题行 + 「参考答案：」**（题面**甚至不以问号结尾**）。**通用解法是「锚点法」**：扫出所有「参考答案：」的位置，往前找最近一条非空行即题面；再叠加编号前缀正则处理纯编号分节。
>   - **section id 里含空格**（`section-Agentic RAG与GraphRAG深度解析`）→ **shell 传参会被拆散**，该分节静默变 0 命中。**必须从 HTML 里正则抓全部 id、在 Python 内部遍历**，不要把 section 名当命令行参数传。
> - **本轮新开采的 section（此前 31 个未开分节里的主要部分）**：`腾讯-面试题与面经`（42）、`百度-面试题与面经`（42）、`美团-面试题与面经`（15）、`快手-面试题与面经`（24）、`蚂蚁集团-面试题与面经`（22）、`华为-面试题与面经`（18）、`小红书-面试题与面经`（9）、`字节跳动-面试题与面经`（10）、`阿里巴巴-面试题与面经`（11）、`通用知识-Context Engineering上下文工程`（87）、`通用知识-模型微调完全指南`（84）、`通用知识-Agent框架全景`（34）、`通用知识-Agent核心概念与设计模式`（27）、`通用知识-RAG核心知识与面试题`（11）、`通用知识-LangChain与LangGraph深度解析`（9）、`通用知识-技术知识点汇总`（3），以及 `*-真实面经-网络实录` 系列（百度 49 / 快手 53 / 美团 47 / 蚂蚁 46 / 华为 45 / 腾讯 35）。
> - **仍然 0 命中的分节（4 个）**：`通用知识-八股文题库-DataWhale开源`、`通用知识-其他公司面经-快手携程等`、`字节跳动 / 阿里巴巴 / 小红书-真实面经-牛客实录`（这三个已知**只有问题无答案**）、以及全部 `*-岗位要求`。前两个**下轮需按坑 53 再核一次格式**（本轮用锚点法仍为 0，可能是纯链接列表或表格布局）。
> - **L0 取证的新坑（SKILL.md 坑 55）**：**DiskANN 论文根本不在 arXiv**——凭记忆写的 `arXiv:1906.04824` 实际是一篇**经济学论文**（"Advertising in an oligopoly…"）。正确出处是 **NeurIPS 2019**（`papers.nips.cc/paper/9527-...`），且 **PDF 元数据标题是 "Rand|NSG: …"、论文首页标题才是 "DiskANN: …"**（proceedings 沿用旧名）。另外 PDF 字体编码会把词拆开（"Fast" → "F ast"），搜关键词必须**去空白子串匹配**。**纪律：写进题目的 arXiv id 必须先核 `citation_title`，title 对不上就是 id 记错了。**
> - **差集分析（`gap-audit.py`）**：技术类面经题粗估已覆盖 **211/371**；主题空白仍报 2 项（`延时消息 / 内存态持久化`、`同域并发连接数`），二者**均为已知误报**（前者是 Java 消息队列题，后者被误判为浏览器连接数上限）。
> - **本轮判定为「有价值但未录」的候选（留待下轮）**：
>   - 「**模型如何理解时间** / 带时间窗口的对话系统」（蚂蚁集团分节）——工程味足但 L0 依据偏薄；
>   - 「**RAG 检索内容与模型自身知识冲突**」（华为分节）——与既有 `{#p0-rag-recall-quality-rerank}`、`{#p1-hallucination-prevention}` 有边界争议，需先想清楚单一考点；
>   - 「**多 Agent 互相确认的死锁**」（`mianjing.json` 低分项）——分布式互斥角度好，但缺 L2 站面多源印证；
>   - 「**大模型上线后的线上监控指标**」（腾讯分节）——与既有评测体系题可能争考点；
>   - 「**TTFT 首 token 延迟优化**」——与既有 Prompt Caching / 链路延迟题重叠度高。
> - **下一轮选题建议**：①先核 `通用知识-八股文题库-DataWhale开源` 与 `通用知识-其他公司面经-快手携程等` 这两个仍 0 命中的分节格式（可能是表格/链接布局）；②从 `通用知识-Context Engineering上下文工程`（87 条）与 `通用知识-模型微调完全指南`（84 条）里挖**尚未覆盖**的概念型考点（充分性 / 信息密度 / 选择性上下文 / 数据配比等）；③`项目实战-*` 三个分节（32 / 38 / 39 条）**只有需求描述、无参考答案**，适合当**真实情境题面素材**，答案仍须 L0 补齐；④牛客上**新增**面经帖（`mianjing.json` 的 14 个 id 已全部开采，勿重复）；⑤镜像仓新提交。

> **2026-10-29 开采记录（Hub 主站第四轮：全站 50 个 section 双提取器重扫）**：本轮把 Hub 主站**全部 50 个 section**（上一轮记的是 47）用**两套提取器**重扫——`hub_extract.py`（锚点法 + 编号前缀法，挖 Q&A）与 `hub_headings.py`（抓 h1~h4 标题，挖概念）——共得到 **662 组带答案 Q&A + 1291 条概念标题**，出题 **5 道**——**Chain-of-Thought 的规模门槛**、**ReAct vs Plan-and-Execute**、**Self-RAG 自适应检索**、**Agent 公开基准选型**、**知识冲突消解**。
> - **本轮最大坑是「分节有两种型」（SKILL.md 坑 57）**：上一轮记录的「模型微调完全指南 84 条 / Context Engineering 87 条」**是标题数不是 Q&A 数**；用锚点法去提这两节只出 1 条 / 16 条，因为它们是**指南型**分节，内容在 `<h3 class="md-h3">` 标题里而没有「参考答案：」。**提取结果骤降时不能判定「分节没内容」**，必须先判型。
> - **差集复核必须大小写敏感（SKILL.md 坑 58）**：`grep -ril "ReAct"` 命中 212 个文件（Vue 的 `reactive`），改 `grep -rn` 后只有 7 处——差点误判「ReAct 已覆盖」而放弃选题。反向也踩了：`Lost in the Middle` 命中 3 个文件，**打开一看只是既有「Token 预算」题里的一个 bullet**，差点重复出题。
> - **arXiv id 错了两个（SKILL.md 坑 56）**：Plan-and-Solve 凭记忆写成 `2205.04091`（**实为一篇 Weyl 拟微分算子数学论文**，正确是 **`2305.04091`**）；`2310.06769` 是 NLS 孤子物理论文。**年份号差一位就完全不相干**，已改用 arXiv API 按标题反查 + 批量核 `citation_title`。
> - **「通用知识-」系列已接近采尽**：本轮全量提取后，`大模型推理优化与部署`（88 条标题）、`模型微调完全指南`（100 条标题）、`Context Engineering`（41 条标题）三节**内容 90% 与既有题重叠**（vLLM / PagedAttention / FlashAttention / 投机解码 / KV Cache / LoRA / QLoRA / 上下文压缩全库已有专题）。**真正的新矿在「公司分节」的冷门公司**：华为 18 条、蚂蚁 22 条、阿里巴巴 11 条、腾讯 9 条、小红书 9 条、字节 10 条——这些分节**带一线参考答案**且考点不撞车，本轮的「知识冲突消解」（华为分节）与「公开基准」即出自此列。
> - **证伪轮（2026-10-29）**：本轮对关键断言各做了一轮反面检索，**未发现实质反例**：
>   - **CoT 规模门槛**：检索到的多份解读（含论文 Table 2 原始数据）**与论文口径一致**——「below roughly 100B parameters, adding reasoning steps does not help and sometimes hurts」「Small models write fluent-looking but logically broken chains」。**注意二手解读里把阈值写成「约 10B 以下会掉分」（对应 LaMDA 420M 与 UL2 20B 的行），这与论文原文「~100B 才有收益」并不矛盾——两者分别说「收益出现的规模」与「明显掉分的规模」**，答题时以**论文原文**为准，不引二手博客的阈值。
>   - **Plan-and-Execute 溯源**：检索**证实**了官方出处——LangChain 博客明写 inspired by **BabyAGI + Plan-and-Solve paper**，且初始实现的 **executor 就是 Action Agent**。据此**补写进题目**（原先只有 L2 面经口径，现升级为官方博客口径）。
>   - **Self-RAG / 公开基准**：数字均直接取自论文正文表格（落库前逐条 grep 复核），未采用二手解读中的转述数字。
>   - **公开基准的缺陷（**找到实质性反面证据**）**：`web_search` 通道本轮返回 `MATRIX_TOOL_REQUEST_FAILED`（**已知缺口：改用 arXiv API 反查**），改用 `export.arxiv.org/api/query` 按 `ti:` / `abs:` 检索，**找到 4 篇直接质疑 SWE-bench 的论文**：**2506.12286**（The SWE-Bench Illusion，用诊断任务区分「记忆 vs 推理」）、**2512.10218**（Does SWE-Bench-Verified Test Agent Ability or Model Memory?，**跨基准 3 倍 / 定位文件 6 倍**）、**2505.23419**（SWE-bench-Live）、**2509.16941**（SWE-Bench Pro）。**已据此把 Q4 从「污染是理论风险」升级为「污染已被量化实证」**。
> - **本轮判定为「有价值但未录」的候选（留待下轮）**：
>   - 「**模型如何理解时间** / 带时间窗口的对话系统」（蚂蚁集团分节）——连续两轮被 defer，**L0 依据仍偏薄**（是工程惯例而非有论文支撑的机制），但工程味足；等出现有出处的「LLM 时间感知」研究再录。
>   - 「**大模型上线后的线上监控指标**」（腾讯分节）——与既有评测体系题可能争考点。
>   - 「**TTFT 首 token 延迟优化**」——与既有 Prompt Caching / 链路延迟题重叠度高。
>   - 「**DoRA / LoRA+**」（模型微调完全指南）——与既有「LoRA vs QLoRA」题**争同一考点**；本轮按纪律**不另立题**，建议作该题追问扩展（DoRA = arXiv:2402.09353，2024-02-14，已核 id→title）。
>   - 「**HyDE / 语义分块 / Reranker**」——继续沿用上一轮判定：**与既有 RAG 召回质量题相邻**，不另立题。
> - **2026-10-30 更正**：上面「①先按坑 57 的指南型提取器再核一次」**已由 2026-10-30 轮次解决**——这两个分节是**第三种格式（纯问题行清单）**，既不是 Q&A 型也不是指南型，须按 SKILL.md 坑 59 判型处理。**②`项目实战-*` 三节也已开采**：其「常见追问及回答」块有可用答案（proj-rag 30 条 / proj-multiagent 36 条 / proj-prod 33 条），已据此开出「AI 应用可观测性」一题。详见本文件末尾 **2026-10-30 开采记录**。

> **2026-10-30 开采记录（Hub 主站第五轮：两个「第三型」分节 + 牛客热帖深挖）**：本轮从 Hub 主站与「高频拷打题-牛客热帖」分节出题 **4 道**——**VLM 模态对齐（CLIP + LLaVA）**、**AI 应用可观测性（OTel GenAI 语义约定）**、**Embedding 字段分工与结构化过滤**、**个性化 RAG（用户画像注入）**。
> - **本轮最大坑是「分节有第三种格式」（SKILL.md 坑 59）**：`通用知识-八股文题库-DataWhale开源`（84 行）与 `通用知识-其他公司面经-快手携程等`（276 行）**连续三轮被判为「0 命中 = 无内容」**——它们既没有「参考答案：」锚点，也没有 `N.` / `Q:` 编号前缀，是**纯问题行清单**。**任何 0 命中的分节都必须打印前 30 行原文判型**（Q&A 型 / 指南型 / 纯问题行型）。
> - **L0 取证的新坑（SKILL.md 坑 61，修正坑 51）**：`arxiv.org/html/<id>` 的覆盖范围**远超**「2023-12 之后」——CLIP（2021-02，**873KB**）、EWC（2016-12，**152KB**）、Self-Consistency（2022-03，**360KB**）全文均可取，而同轮 ar5iv 反而多次返回空。**修正后的优先级**：`arxiv.org/html`（无版本号）→ `v1`/`v2` → ar5iv（重试）→ PDF 去空白匹配。**这条直接打开了 VLM 一类只有 2021 年论文支撑的考点。**
> - **本轮核过的 arXiv id（全部逐条核过 `citation_title`）**：CLIP **2103.00020**（2021-02-26）、LLaVA **2304.08485**（2023-04-17）、eBay 个性化 Embedding **2102.06156**（2021-02-11）、MTEB **2210.07316**（2022-10-13）。**顺手纠错**：`2210.09261` 其实是 **BIG-Bench 论文**（*Challenging BIG-Bench Tasks…*），**不是 GoT**（GoT 是 `2308.09687`）——又一个「年份号差一位就完全不相干」的实例。
> - **本轮判定为「有价值但未录」的候选（留待下轮）**：
>   - 「**ToT / GoT 树搜索推理**」（DataWhale「规划能力的主流方法：CoT / ToT / GoT」）——**全库 0 命中**，但与既有 `{#p1-chain-of-thought-scale-threshold}` 争同一考点（该题已含 Self-Consistency 一节，同属「提升推理路径质量」家族）→ **不录**，见 SKILL.md 坑 62。
>   - 「**MMLU / HumanEval / Big-Bench 等 LLM 基础能力基准**」——**全库 0 命中**，但与既有 `{#p1-agent-public-benchmark-selection}` 争同一考点（该题已把「公开榜单不能当验收信号」论证完整）→ **不录**。
>   - 「**并行工具调用（一次返回多个 tool_calls 的执行语义）**」——**全库 0 命中**（`tool_calls`、`并行工具` 均 0），但**缺 L2 一线出处**：Hub 与已知牛客来源里都没有成组的该主题题面，DataWhale 只有「Tool Use / Function Calling 原理」这类宽泛条目 → **记为缺口**，等出现出处再录。
>   - 「**HNSW / IVF 检索参数调参（ef_search / nprobe）**」——**全库 0 命中**，但与既有 `{#p1-vector-index-hnsw-vamana-diskann}` 同族 → **不另立题**，已作为新题「Embedding 字段分工」的追问方向收录（post-filter 与 `ef_search` 的耦合正是 pgvector 官方文档点名的场景）。
> - **差集分析**：本轮对全库做了 60+ 个 AI 主题关键词的**大小写敏感**覆盖扫描（坑 58），确认真正的零覆盖区是 **VLM / 多模态 / CLIP / 对比学习 / 视觉编码器 / 投影层**（全部 0 命中）、**结构化过滤 / 个性化 RAG / 用户画像注入**（0）、**OTel GenAI 可观测性**（仅作为链接出现过）。其余高频主题（混合检索、BM25、RRF、多路召回、语义缓存、降级链、灰度发布、Tool 描述、MMLU 等）**均已被既有题覆盖或属既有题追问**。
> - **下一轮选题建议**：①**重跑 `通用知识-八股文题库-DataWhale开源` 与 `通用知识-其他公司面经-快手携程等` 这两个第三型分节**（本轮只精读了 VLM 与 RLHF 节，**其余「评估 / 开放性问题 / 多模态」子节尚未逐条过覆盖判定**）；②按坑 59 给 `hub_extract.py` 增加**纯问题行抽取器**，让第三型分节能自动进候选池；③牛客上**新增**面经帖（`mianjing.json` 的 14 个 id 已全部开采，勿重复）；④镜像仓新提交（`front-end-interview-handbook` 停在 2026-10-04、`interview-question` 停在 2025-09-07，**两仓仍无新增**）。

> **2026-11-05 开采记录（牛客搜索页通道复活；Hub 与镜像仓双通道确认枯竭）**：本轮出题 **4 道**——**多 Agent 拓扑选型（中心协调者 vs 自组织 swarm）**、**跨 Agent 交接消息契约与授权不可转授**、**Skill 粒度划分与换基座模型的可迁移性**、**上下文压缩的可验证性**。
> - **本轮最大发现是「第三条真题通道」**（见 SKILL.md 坑 63）：`mianjing.json` 停更（仍停在 2026-10-20）导致**帖 id 差集恒为空**，但**牛客搜索页 `nowcoder.com/search/all?query=...&type=all` 本身是 SSR 渲染的**，`curl` + Chrome UA 即可拿到**带标题、日期与正文预览**的结果列表，预览里直接含真题题面。用 4 组关键词 × 2 页共捞出 **59~65 帖**。
> - **三条通道的枯竭状态必须逐条核实后再写结论**（SKILL.md 坑 64）：
>   - **Hub 主站**：本轮 `index.html` 为 **1,356,052 字节**，与上一轮记录的「约 1.35MB」**一致** → 50 个 section 内容**未变**，50 个分节已全部开采过；
>   - **L2 镜像仓**：`front-end-interview-handbook` 仍停在 **2026-10-05**、`interview-question` 仍停在 **2025-09-07**，两仓**无新增 AI 考点**（注意 `--depth 1` 浅克隆只有 1 个 commit，「最近 5 次提交」类命令在镜像仓上无意义）；
>   - **牛客搜索页**：**本轮唯一有效通道**。
> - **本轮开采的牛客帖（L2 一线出处）**：
>   · `nowcoder.com/feed/main/detail/fc1899a553c7462585f18749c4b37bbb`（**携程 agent 二面**，2026-11-02）→ **Agent 拓扑选型**（拆解粒度判断 / 协调者模式与 swarm 对比 / 中心单点局限与容错 / 动态重规划风险）、**Skill 粒度划分**、领域路由误分不可挽回、人机结论分歧；
>   · `nowcoder.com/feed/main/detail/9d70e1b461fc481dba8f7d6875577d95`（**长鑫存储 agent 开发面经**，29 问连问 Claude Code 协调者模式）→ 同上「多 Agent 拓扑」考点的**成组题面**（中心 Agent 模式的冲突、拆分无法完全隔离怎么办）；
>   · `nowcoder.com/feed/main/detail/297fc651e816433e96f5a161ab6f8cd2`（**「现在面开发，怎么全是大模型」**，2026-07-29）→ **交接消息契约**（目标 / 约束 / 证据 / 进度 / 产物 / 下一步归属 / 接收方如何检查）、**压缩可验证性**（拿同一批任务回放，查禁止事项有没有丢、后续步骤还能不能接上）；
>   · `nowcoder.com/feed/main/detail/d12bb219356247b6ab0ec2504b7a058e`（**Agent 面试高频题单**）→ **多 Agent 拓扑**（顺序 / 分层 / 辩论 / 竞争）与**通信形态**（共享消息池 vs 点对点对话）、「规划器与执行器之间传哪些信息」；
>   · `nowcoder.com/feed/main/detail/e7981675c7a44b098d97e90a854f9c3c`（**27 校招-恒生电子 AI 面试**，2026-09-23）→ 多智能体仲裁 / 语义感知层级多粒度分块 / 「口径匹配率」等**候选线索**（本轮判定与既有题同族或缺 L0，未录）；
>   · `nowcoder.com/feed/main/detail/23401c14bf8f4fc2b4818f6cb8586049`（**科大讯飞飞凡计划**，2026-10-12）→ **换底层模型是否要重调 Skill**、Skill 规模大时人工维护不可行 → **Skill 粒度与可迁移性**的追问链；
>   · `nowcoder.com/feed/main/detail/7b1b40fda3244715a82bcb4a821ca887`（**字节 AI Agent 开发秋招一面**）→ 上下文窗口大小如何确定 / 过大 Context 的代价 / 多 Agent 为何要中心化编排（**已由既有 Token 与四层分工题覆盖，未录**）。
> - **L0 核验（本轮全部走官方原文，未凭记忆）**：Claude Code 官方文档 `agent-teams`（team lead / teammates 结构、与 subagents 的官方对比表、共享任务列表、**实验特性且默认关闭**、**非交互模式不 spawn teammates**）、`cross-session-messaging`（**「消息是一段文本，不是对方的会话历史或文件」**）、`sub-agents`；`agentskills.io` 的 `specification.md` / `skill-creation/best-practices.md` / `skill-creation/evaluating-skills.md`（**粒度判据原文**、渐进式披露、`description` 1024 字符上限、触发评测口径）；Anthropic `effective-context-engineering-for-ai-agents`（**compaction 的官方定义与「保留什么 / 丢弃什么」的选择艺术**、attention budget）。**均已写入 `contributors/authoritative-sources.md` 的版本基线表（新增 4 行）。**
> - **本轮判定为「有价值但未录」的候选（留待下轮）**：
>   - 「**语义感知 + 层级多粒度分块**」与「**口径匹配率**」（恒生电子 #12~#16）——与既有 `{#p1-rag-parent-child-index}`、召回质量题**同族**，且「口径匹配率」是**企业内部口径而非通用指标**，缺 L0 依据 → **不录**；
>   - 「**上下文压缩怎么验证没压坏**」——本轮**已录**（作为独立题），但其回放验证方法仍可作既有压缩题的**追问扩展**；
>   - 「**领域路由分错是否不可挽回**」「**人和 Agent 结论分歧**」——与既有 `{#p0-rag-intent-routing-multikb}`、多 Agent 冲突仲裁题同族 → **不另立题**；
>   - 「**Agent 自己调工具做根因分析**」（携程 #9/#10 故障库不完善时怎么办）——与既有 `{#p1-agent-failure-attribution-small-model}`（离线人工归因）边界有争议，**在线自诊断**这一层值得单开，但本轮缺 L0 依据 → **留待下轮**；
>   - 「**Agent 批量任务并发：动态限流、优先级调度、故障隔离防雪崩**」（字节交易与广告面经）——与既有 `{#p0-agent-sandbox-pool-scheduling}` 同族 → **不录**；
>   - 「**1M 上下文仍不够**」「**长上下文压缩成五层追问**」——与既有压缩题 / Token 题同族 → **不录**。
> - **下一轮选题建议**：①**首选牛客搜索页**——用新关键词组合（如「Agent 沙箱 并发」「多智能体 通信」「Skill 路由」「上下文 超限」「MCP 安全」）继续捞新帖，**注意逐个 URL 抓 + 间隔 20~30 秒**；②Hub 主站**字节数未变，已确认枯竭**，不必重复全站开采；③L2 镜像仓两仓停更，**不必重复挖**；④`通用知识-八股文题库-DataWhale开源` 的「七、开放性问题」子节**本轮已逐条复核，全部为开放性/行业判断题，缺 L0 依据 → 不录**。
> **2026-11-10 开采记录（牛客搜索页第二轮 + `llm-master` 面经仓首次开采）**：本轮出题 **3 道**——**Agent 工具调用链路的凭据隔离与授权边界**、**幻觉的检测与度量（事实性 vs 忠实性）**、**生成模型评测（多样性与准确性）**；另给既有「Agent = Model + Harness」题补了 1 条追问。
> - **三条通道的枯竭状态（按 SKILL.md 坑 64 逐条核实）**：
>   - **语料池差集**：`mianjing.json` 仍停在 **2026-10-20**（385 条 / 14 个 distinct post id 全部开采过），**差集恒为空，不能据此推断「没有新帖」**；
>   - **站点 / 镜像通道**：34 个镜像仓已刷新（`whatwg-html` 2026-11-09、`vite` 2026-11-09、`wasm-spec` 2026-11-06 等），**L2 题库仓无新增 AI 考点**（`interview-question` 仍停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；**Hub 主站本轮未复查字节数**（上轮 1,356,052 字节）；
>   - **站点搜索通道**：**本轮唯一有效通道**——8 组关键词 × 2 页，捞到 **47 个 distinct post id**，其中 AI/Agent 相关约 18 个。
> - **本轮新发现的通道（坑 68）**：`llm-master` 仓的 `docs/interview/llm/20260506bytedance.md`（字节 Agent 开发四面 **21 题全解析**，32KB，GitHub raw 直取）是**带答案正文的高价值 L2 源**，此前从未开采；其中「工具调用的安全问题（Key 泄露、敏感信息暴露）」与「生图/生成模型的多样性和准确性评测」直接开出 2 道新题。
> - **本轮开采的牛客帖（L2 一线出处）**：
>   · `nowcoder.com/feed/main/detail/17d995811f6f4b509fdcef6389dcf54c`（**启云方 ai 应用开发 一面面经 10.30**，56 问）→ **权限风险控制**（#45）、**生产可用 Agent 的安全设计**（#53）、**会话隔离**（#46，判定与沙箱池题同族未录）、**复合意图拆分**（#54，判定与意图路由题同族未录）；
>   · `nowcoder.com/feed/main/detail/7cab90ca59084f64bc19d1cb13935937`（**顺丰 agent 开发 一面**）→ 「Agent 没法自验证怎么解决」「Agent 状态机管理」「tool 调用死循环」「沙箱怎么设计」——**全部与既有题同族，未录**；
>   · `nowcoder.com/feed/main/detail/a9e773c96cae4a8ebbca23d84f59cb8c`（**美团 + 阿里二面**，问 nexus-agent-pro）→ 文档入库质量判定（#7）、切分规则（#8）、三路召回合并（#5）、粗过滤 → 候选集 → 重排（#6）——**全部与既有 RAG 题同族，未录**；
>   · `nowcoder.com/feed/main/detail/712626e9f6114e6ebdffe11d83d19ff7`（**长鑫存储 AI 全栈开发 一面**，10.30）→ 「harness 会不会被模型取代」——**并入既有「Agent = Model + Harness」题作追问 4**；
>   · `nowcoder.com/feed/main/detail/1d067ce539c64d3988eabb9b646ef8a0`（**美团 Agent 开发一面凉经**）、`5a4f138ab80f4d05a104244ff72052f0`（Java 后端 AI Agent 方向）—— **无新增考点**。
> - **本轮 L0 核验（全部逐条核 `citation_title`，见坑 69）**：
>   - **MCP 2026-07-28 授权规范**（本地镜像 `repos/specification/`）：授权为 **OPTIONAL**；HTTP 传输 SHOULD 遵循、**STDIO 传输 SHOULD NOT 遵循并改为从环境变量取凭据**；受保护 server 扮演 OAuth 2.1 资源服务器、client 扮演 OAuth 2.1 客户端；**MUST** 校验 audience、**MUST NOT** 透传 token、**MUST** 安全存储令牌、**SHOULD** 短时效、公开客户端 **MUST** 轮换刷新令牌；Scope Minimization 为渐进式提权（`WWW-Authenticate` + `scope="..."`，可只签发子集）。**OWASP LLM Top 10（2025）** 编号现场核对：**LLM02 = Sensitive Information Disclosure、LLM06 = Excessive Agency**。
>   - **arXiv id 现场核对结果**：AlignScore = **2305.16739**（2023-05-26，355M 参数，22 基准、19 个未见过）、FActScore = **2305.14251**（2023-05-23，ChatGPT 人物简介任务原子事实支持率仅 **58%**）、RARR = **2210.08726**（2022-10-17）、幻觉综述 = **2309.01219**；FID = **1706.08500**（2017-06-26）、FID 无偏性 = **1911.07023**（2019-11-16）、Rethinking FID = **2401.09603**、CLIPScore = **2104.08718**（2021-04-18）、生成侧 P&R = **1904.06991**（2019-04-15）、ImageReward = **2304.05977**（2023-04-12）、VQAScore = **2404.01291**（2024-04-01）、LIM-RA = **2404.06579**。⚠️ **本轮凭记忆写错两个**（AlignScore 记成 2305.14139、RARR 记成 2104.06861），见坑 69。
> - **证伪轮（2026-11-10）**：
>   - **幻觉检测度量**：AlignScore 的训练集含噪（**LIM-RA 用约 10% 数据量超过原版**）；**通用对齐函数并非处处最优**（细粒度指标 DAE / QuestEval 在特定数据集上仍更好）；NLI 类度量在长文档与多跳推理上会掉。→ 已在题目中写成「度量互补而非替代」。
>   - **生成模型评测**：**FID / IS 是有偏估计且偏差项依赖被评估模型本身，固定样本数消不掉**（arXiv:1911.07023）；FID 与人类判断相悖、反映不出渐进改进、样本量一变结果就变（arXiv:2401.09603）；CLIP Score 在组合式 prompt 上饱和（VQAScore 论文给出对照）；偏好模型有训练分布偏置与审美偏置。→ 已写进题目的「失效面」小节。
> - **本轮判定为「有价值但未录」的候选**：见上方缺口表（多 Agent 死锁、知识库数据质量门禁、Agent 在线自诊断）。
> - **下一轮选题建议**：①继续用牛客搜索页，但**换关键词**（不要再翻页，见坑 67）——如「Agent 灰度」「模型路由 降级」「评测集 构建」「Agent 权限 隔离」；②**继续挖 `llm-master` 的 `docs/interview/llm/` 目录**（本轮只开了 1 个日期文件）；③找第二条「多 Agent 死锁」的 L2 出处；④找「知识库数据质量门禁」的 L0 依据（近重复检测 / 矛盾检测）以划清与既有入库流水线的边界。

> **2026-11-11 开采记录（`llm-master` 目录首次全量摸底 + 牛客搜索页第二轮新帖）**：本轮出题 **4 道**——**工具返回值的上下文预算**、**代码检索 vs 向量 RAG**、**记忆介质选型（Markdown 文件 vs 向量库）**、**Agent 写文件的并发一致性（CAS + worktree 隔离）**；另给既有「结构化输出」题补了 1 条追问。
> - **三条通道的枯竭状态（按 SKILL.md 坑 64 逐条核实）**：
>   - **语料池差集**：`mianjing.json` 仍停在 **2026-10-20**（385 条 / 14 个 distinct post id 全部开采过），**差集恒为空，不能据此推断「没有新帖」**；
>   - **镜像通道**：34 个仓已刷新（`rolldown` 2026-11-10、`whatwg-html` / `vite` / `vercel-ai` / `specification` / `rspack` / `openai-agents-python` / `biome` 均 2026-11-09），**L2 题库仓仍无新增 AI 考点**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；
>   - **站点搜索通道**：**本轮有效**——6 组关键词里 4 组被频控成 6KB 骨架页，成功的一组拿到 **16 个 post id、其中 13 个从未开采**。
> - **本轮最大发现是「`llm-master` 目录比想象的大得多」**（见 SKILL.md 坑 72）：`docs/interview/llm/` 实为 **30 个文件 / 约 696KB**，此前只开采过 1 个。用 GitHub contents API 列出目录（带 `size`）后按厚度优先下载 26 个，本轮据此挖出**代码检索**（`claude_code_grep_rag_interview.md`）这条全新考点。
> - **本轮开采的牛客帖（L2 一线出处）**：
>   · `nowcoder.com/feed/main/detail/25f0445d66b947bf9f979c6acdbf9fef`（**千问 agent 社招一面**，阿里 P7 社招）→ **记忆为什么用 Markdown 文件维护、它和 RAG 差在哪**（追问 #3，与蚂蚁集团帖互相印证）、**上下文溢出改用结构化对象承接**（#16/#17）、**工具参数传错后如何让模型观察错误并纠正**（#10，与既有「重试风暴」题同族未录）、**Neo4j 图方案 vs LangGraph 图式运行时**（#7，与既有框架选型题同族未录）；
>   · `nowcoder.com/feed/main/detail/f2126e0d7f3745babb33e8c672253618`（**蚂蚁集团 AI Agent 开发面经**）→ **记忆用 Markdown vs RAG 的差异**（#3）；
>   · `nowcoder.com/feed/main/detail/3b05460868c7429193e93f8d09f62794`（**蚂蚁 Agent 日常一面凉经**，纯技术、无八股）→ **read 工具读 10 兆文件如何不撑爆上下文**（追问 #2）、**主流 coding agent 的元工具（read / edit / bash）设计差异**（#1）、**edit 工具在用户与 Agent 同时改文件时的增强**（追问 #3）；
>   · `nowcoder.com/feed/main/detail/d9d6a1ea1adc41b4a44ca47b535e9994`（**秋招 蚂蚁 AI 应用方向技术面经**，支付服务方向）→ **JSON 符合 Schema 但内容判断错了怎么发现**（#7，**归入既有结构化输出题的追问**）、**压缩把「不能修改生产配置」变成「修改生产配置」并写入长期记忆怎么发现和避免**（#12，**归入既有压缩可验证性题的追问，不另立题**）；
>   · `nowcoder.com/feed/main/detail/600fa3f292654e02ab227d923206a158`（**阳光保险 AI 应用开发二面**）→ **Claude Code 的 hook 与 CLAUDE.md 的区别**（#10，与既有 HITL 拦截题同族未录）；
>   · `nowcoder.com/feed/main/detail/34dd692b16c84c059daeb00866533d96`（**成都小厂 agent 面经**）→ **DeepSeek / Qwen 对工具调用与结构化输出支持差异如何兼容**（#10，本轮缺 L0 未录）、**多轮对话固定 Prompt 前缀与 Token 缓存命中率**（#12/#13，已被既有 Prompt Caching 题覆盖）；
>   · `nowcoder.com/feed/main/detail/6d45897f57b0484eb9863bc991993866`（**秋招 淘天 AI Agent 一面面经**）→ **Agent 请求授权 / 追问时执行流程怎么暂停与恢复**（已被既有 HITL 题覆盖）、**记忆的时效性、衰减与更新**（已被既有记忆分层题覆盖）——本轮该帖正文抓取失败（`未抽取到正文`，坑 27），题面取自搜索页预览。
> - **L0 核验（本轮全部走 Claude Code 官方原文，未凭记忆写）**：见 `contributors/authoritative-sources.md` 版本基线表新增 4 行——**工具返回值与上下文预算**（`Read` 单次 25,000 tokens / 256 KB 拒绝线 / `PARTIAL view`、`Grep` 默认只回路径、`Glob` 100 文件上限与截断标记、`Bash` 30,000 字符内联 + 2,000 字符预览、压缩后 >5,000 tokens 文件只回 `Referenced file`）、**代码检索 vs 向量检索**（官方工具集只有 `LSP` / `Glob` / `Grep` / `Read`，**没有向量检索**）、**文件式记忆与向量库式记忆**（auto memory 目录结构、四类 type、索引 200 行 / 25KB 上限与**超限整段丢弃**）、**写文件并发一致性**（`Edit` 的精确替换与 CAS 语义、三道闸门、`PARTIAL view` 不算读过、非 UTF-8 拒绝、**worktree 隔离优先于冲突检测**）。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**跨模型工具调用 / 结构化输出兼容层**」（DeepSeek / Qwen / Anthropic 的 schema 严格性、并行 `tool_calls`、参数类型强制差异）——**全库 0 命中**，但缺 L0（需逐个核三家官方 API 文档），本轮不硬凑，**留待下轮**；
>   - 「**HITL 的挂起与恢复**」「**记忆时效性与衰减**」「**Schema 语义校验**」「**压缩的否定语义反转**」「**Claude Code hook vs CLAUDE.md**」「**RAG 召回质量**」「**Skill 粒度与路由**」「**Agent 与 Workflow 选型**」「**多 Agent 拓扑**」——全部命中既有题或与之同族（见 SKILL.md 坑 74 的判定口诀）。
> - **下一轮选题建议**：①**继续挖 `llm-master` 的 `docs/interview/llm/` 剩余文件**——本轮已下载 26 个但只精读了 7 个，`harness_interview.md`（37KB）、`multi_agent_communication_interview.md`（24KB）、`production_agent_architecture_harness_org_talent.md`（27KB）、`agent_harness_observability_interview.md`（28KB）、`spec_driven_development_interview.md`（26KB）尚未逐题过覆盖判定；②**补「跨模型工具调用兼容层」的 L0**（三家官方 API 文档逐条核）；③**牛客搜索页继续换关键词**（本轮有效关键词是「AI Agent 面经」，其余 5 组被频控）；④`mianjing.json` 差集仍恒为空，**不要再据此下「无新帖」结论**。

> **2026-11-14 开采记录（牛客搜索页第三轮：换关键词 + `llm-master` 目录第三轮 + MCP 规范并行工具调用）**：本轮出题 **3 道**——**Agent 自进化的数据供给与质量闭环**、**会话生命周期（压缩 / 清空 / 归档的语义边界）**、**并行工具调用的执行语义与结果回填契约**。
> - **三条通道的枯竭状态（按 SKILL.md 坑 64 逐条核实）**：
>   - **语料池差集**：`mianjing.json` 仍停在 **2026-10-20**（385 条 / 14 个 distinct post id 全部开采过），**差集恒为空，不能据此推断「没有新帖」**；
>   - **镜像通道**：34 个仓已刷新，关键 L0 仓均在 **2026-11-12~13**（`specification` 11-12、`whatwg-html` / `vite` / `biome` / `rolldown` / `rspack` / `vercel-ai` 11-13）；**L2 题库仓仍无新增 AI 考点**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；
>   - **站点搜索通道**：**本轮唯一有效通道**——6 组关键词里 3 组被频控成 6KB 骨架页，成功 3 组共得 **7 个 distinct post id（全部从未开采）**。
> - **本轮牛客帖（L2 一线出处，均为 2026-11-14 新开采）**：
>   · `nowcoder.com/feed/main/detail/617d30ab75dc40db81b291b8b98dfb13`（**字节 Agent 开发实习生一面 29 届**）→ **Agent 自进化**整簇（#3 询问对自进化的理解、#4 自进化产物与提取标准、#5 进化数据从哪来与如何判断高质量、#6 为什么必须在沙箱环境做、#7 沙箱快照/回滚时机、#8 沙箱隔离怎么做、#9~#14 评测体系与 harness 构建、评测维度与业务场景结合）→ **开出「自进化数据供给与质量闭环」一题**；
>   · `nowcoder.com/feed/main/detail/379094262c7f4bc39d325746eea608ce`（**1 小时秒杀 agent 八股——容错性**，20 题带出现次数：重试降级 30 次、幻觉检测 25 次、鉴权控权 16 次、幂等与部分成功 10 次、限流熔断 8 次、SSE 断连续传 5 次、Runtime 调度与 Worker 边界 4 次；正文另含**小红书 Agentic 端侧推理优化实习生一面**的追问清单）→ **产出「并行工具调用」一题的 L2 线索**（并经 `llm-master` 交叉印证）；
>   · `nowcoder.com/feed/main/detail/16675d793c0c42e8a6b46d42fb561561`（**招聘 Agent 二面**）→ **会话策略簇**（数字人 Agent 会话策略怎么设计、一直压缩会话有什么缺点、定时清空上下文可以吗、怎么判断用户意图已经切换、会话结束的候选策略）→ **开出「会话生命周期」一题**；另问「怎么判断一个 CLI / MCP 是 AI-Friendly 的」「Skill 走自动沉淀还是人工定义」——**本轮均未录**（见下方缺口表）。
> - **本轮 L0 核验（全部逐条核 `citation_title`，见坑 69）**：Voyager **2305.16291**（2023-05-25）、ExpeL **2308.10144**（2023-08-20）、LATS **2310.04406**（2023-10-06）、STaR **2203.14465**（2022-03-28）、Reflexion **2303.11366**（2023-03-20）——**5 个 id 全部核对通过**。另核：Claude Code `sessions.md` / `context-window.md`（会话与压缩口径）、Anthropic `parallel-tool-use.md`（结果回填契约）、MCP 2026-07-28 `client/sampling` 的 Parallel Tool Use 一节。
> - **本轮新发现的协议级 L0**：**MCP 2026-07-28 规范 `client/sampling` 有「Parallel Tool Use」一节**（本地镜像 `repos/specification/docs/specification/2026-07-28/client/sampling.mdx`），明写 MCP 允许模型并行发起多个 tool use、Claude/OpenAI/Gemini 均支持、**关闭并行不属于 MCP 核心规范**。配合 Anthropic 官方 `tool_result` 回填契约，**「并行工具调用」从「缺 L0 的缺口」升级为「有 L0 的可录考点」**。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**CLI / MCP 的 AI-Friendly 判据**」——L2 有（招聘二面 + `harness_interview.md`），但官方取证入口受阻：`anthropic.com/engineering/writing-tools-for-agents` 是 **JS 渲染页，curl 只能拿到 79KB 空壳、正文取不到**（见坑 78），MCP 规范里也**没有「AI-Friendly」这一术语**。→ **本轮不录**，等拿到 MCP 官方工具设计最佳实践原文再开。
>   - 「**Harness Engineering / Prompt Engineering / Context Engineering 三者区别**」（`harness_interview.md`）——全库 0 命中，但与既有 `{#p0-agent-model-harness-equation}` **争同一考点**（那题已把 Harness 的六项职责讲全）→ **不另立题**，可作该题追问扩展。
>   - 「**Claude Code 双模型策略（Haiku 快速路径）**」（`claude_code_deep_dive.md`）——全库 0 命中（`双模型` / `Haiku` / `快速路径` 均 0），但属**产品版本相关的实现细节**，改版即变，且与既有 `{#p0-model-routing-fallback}` 考点相邻 → **本轮不录**。
>   - 「**沙箱快照/回滚的时机**」（字节帖 #7）——沙箱本身已被 `{#p0-agent-sandbox-pool-scheduling}` 覆盖，**快照/回滚是其子机制**，考点密度不足以单独立题 → 并入自进化题作为「可回滚边界」的追问。
>   - 「**幂等与部分成功/副作用**」（八股 #10，10 次）——**已被既有 `{#p0-agent-retry-storm-backoff}` 与 `{#p0-agent-state-recovery-resume}` 覆盖**（幂等键、已发生副作用清单）→ **不录**。
>   - 「**SSE 断连后续传与避免重复**」（八股 #17，5 次）——**全库无「续传 / 断点续传」命中**，但仓库 `docs/02.html/04.webapi/01.communication.md` 的 `{#p0-sse}` 与 `{#p0-break-point-upload}` 已覆盖 EventSource 与文件分片续传；**且本库 AI 学科明确推荐 Fetch + ReadableStream 而非原生 EventSource**，HTML 规范的 `Last-Event-ID` 重连机制**不适用于本库推荐的实现路径** → **本轮不录**（见下方缺口表）。
> - **下一轮选题建议**：①**「CLI / MCP 的 AI-Friendly 判据」等拿到 MCP 官方工具设计最佳实践原文即可开**；②继续挖 `llm-master` 的 `docs/interview/llm/` 剩余文件（`agent_interview.md` 与 `claude_code_deep_dive.md` 本轮已过，其余如 `multi_agent_communication_interview.md` / `production_agent_architecture_harness_org_talent.md` / `spec_driven_development_interview.md` 本轮抽取为 0 条，需按坑 59 判型后再核）；③牛客搜索页继续**换关键词**（本轮有效的是「Agent 沙箱 隔离」「Agent 权限 隔离」「多 Agent 通信 协议」）；④`mianjing.json` 差集仍恒为空，**不要再据此下「无新帖」结论**。

> **2026-11-15 开采记录（牛客搜索页第四轮：换关键词 + `llm-master` 目录第四轮 + Claude Code / Anthropic 官方文档取证）**：本轮出题 **4 道新题** + **1 道既有题追问增强**——**生产 Agent 轨迹到训练数据集**、**专用工具契约 vs 万能 Shell**、**工具入参的确定性校验与语义歧义补全**、**Planner 的工具可见性**，并给既有的 `{#p0-rag-recall-quality-rerank}` 补上「多路召回分数融合 / RRF」一节与追问 4。
> - **三条通道的枯竭状态（按 SKILL.md 坑 64 逐条核实）**：
>   - **语料池差集**：`mianjing.json` 仍停在 **2026-10-20**（385 条 / 14 个 distinct post id 全部开采过），**差集恒为空，不能据此推断「没有新帖」**；
>   - **镜像通道**：34 个仓已刷新，关键 L0 仓均在 **2026-11-10~13**（`specification` 11-12、`whatwg-html` / `vite` / `biome` / `rolldown` / `rspack` / `vercel-ai` 11-13）；**L2 题库仓仍无新增 AI 考点**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；
>   - **站点搜索通道**：**本轮唯一有效通道**——6 组关键词里 3 组被频控成 6KB 骨架页，成功 3 组共得 **45 个 distinct post id（其中 39 个此前从未开采）**。**但只抓了 4 个全文**（见坑 87）。
> - **本轮牛客帖（L2 一线出处，均为 2026-11-15 新开采）**：
>   · `nowcoder.com/feed/main/detail/f2995b761244484db735fd2ccf62db50`（**秋招淘天 AI Agent / 大模型应用研发二面**，完整 36 题清单）→ **「十万条轨迹如何清洗成训练数据集」整簇**（#30 数据清洗、#31 哪些问题走 Prompt 优化 vs 进后训练、#33 两条都成功的轨迹怎么构造 DPO 偏好对、#34 正确性/效率/安全性如何权衡、#35 短轨迹一定比长轨迹好吗、#36 长轨迹中的失败恢复是否还有训练价值）→ **开出「生产轨迹到训练数据集」一题**；另 #23~#29（Planner 五步第三步失败怎么办、工具返回是否满足步骤预期、整条重跑 vs 局部重规划、日志/告警/历史故障能否并行、DAG / 调度器 / 状态机并发、超时与失败传播）→ 供下一轮；
>   · `nowcoder.com/feed/main/detail/bab2ccabb366403492901c712278329e`（**10.21 小红书一面面经**，26 题）→ **#21「用户说『用上次那个模型处理这张图』，Agent 如何补齐参数？」+ #22「服务端是否要做类型、范围、资源存在性、权限等校验？」** → **开出「工具入参校验与参数补全」一题**；#20 HITL、#15 压缩降 token 的统计口径**已被既有题覆盖**；
>   · `nowcoder.com/feed/main/detail/0d7eda07a0e74cac81e83d9e5554b9b8`（**1 小时秒杀 agent 八股 —— RAG 与知识库**，20 题带篇数频次）→ **收录淘天一面完整问题清单**，其中 **#15「Planner 和 Executor 的工具集合是什么关系？Planner 如果不知道执行层有哪些工具，怎么制定可执行的计划？」** → **开出「Planner 工具可见性」一题**；该帖的 20 道 RAG 八股里 **#6 增量更新（12 篇）、#7 PDF/表格/图片解析（10 篇）、#13 RRF 融合（5 篇）、#15 Query Rewrite（4 篇）** 四条频次最高，逐条复核后：**#7 已被既有 `{#p0-rag-doc-parse-index-pipeline}` 覆盖**、**#13 已并入既有 Rerank 题的追问**、**#6 与 #15 同族**（见下方缺口表）；
>   · `nowcoder.com/feed/main/detail/0a83b0c337414057bb7b833e15a63eb0`（**小厂 Agent 面试**）、`0df78025653d492d86cc7b7273c2a0c2`（**B 站 AI 应用岗 agent 开发一面**）、`19a587c7a8ce418fb3b1ee733b05d867`（**水滴 AI 全栈一面**）、`bad72b1323274ad5b172039f8bfa4b1`（**网易 agent 开发岗一面**，含「Tool 的 description 怎么设计」「工具调用失败如何处理：重试 / 降级 / 参数修正」）等 **35 个未开采帖**已记录但本轮未抓全文。
> - **本轮 `llm-master` 开采**：目录实测 **29 个文件 / 约 683KB**（此前记录 30 个 / 696KB，差 1 个）。本轮下载 **17 个此前未精读的文件**并按坑 72 的抽法（引号块问句 + `面试官问：` 行 + `问题：` 行，再按坑 79 去重）共抽出 **320 条候选**，其中 **`claude_code_grep_rag_interview.md` 的「为什么不直接开放一个万能 Bash，让模型自己跑 grep、find、cat？」**（含权限边界 / 返回结果可控 / 提示词可教模型三层官方口径）→ **开出「专用工具契约」一题**；`multi_agent_harness_interview.md` 的「一个 Agent 能不能调用所有工具？」「Planner 生成的计划谁来审查？」→ 佐证 Q4。
> - **本轮 L0 核验（全部走官方原文，未凭记忆写）**：**Claude Code `tools-reference.md`**（91KB）—— Glob **100 文件上限 + 截断标记**、Grep **三种输出模式 / ripgrep 诊断错误（v2.1.208 起此前误报 `No files found`）**、Bash **30,000 字符内联 + 2,000 字符预览降级 + `BASH_MAX_OUTPUT_LENGTH` 默认 30,000 上限 150,000**、Read **25,000 tokens / 256 KB 拒绝**、**macOS/Linux/WSL 默认用 Bash 跑 `find`/`grep`（bfs / ugrep）**；**Anthropic `parallel-tool-use.md`**（58KB）—— 每个 `tool_use` 回一个 `tool_result`、`tool_use_id` 匹配、`tool_result` 排在文本前、**不执行也要回 `is_error: true`**、**「Claude 会在下一轮重新发起这次调用」**；**Anthropic `define-tools.md`**（41KB）—— `required` / `input_examples`（**示例非法返回 400**）/ `strict` 档位 / 强制工具调用 / 工具合并与命名空间；**DPO** = arXiv:2305.18290（**2023-05-29**，逐条核过 `citation_title`）；**RRF** = Cormack 等 **SIGIR 2009**（**不在 arXiv 上**，PDF `/Title` 是内部名 `sigir_main.dvi`，以正文标题为准）+ **Elastic 官方 `rank_constant` 默认 60 / 各子检索器等权**。
> - **本轮新增的版本基线行**（`contributors/authoritative-sources.md`）：**专用工具契约 vs 万能 Shell**、**工具入参校验与 strict 档位**、**Agent 生产轨迹到训练数据集与偏好对构造**、**RRF 多路召回融合**。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**Agent 出事故，责任算谁的？**」（`production_agent_architecture_harness_org_talent.md` 追问四）——全库 `追责` / `责任归属` **0 命中**，但**缺 L0 依据**（没有论文或官方实践把「责任归属」讲透），且与既有 `{#p0-agent-hitl-guardrail}` / `{#p1-agent-credential-isolation-tool-authz}` 同族 → **不录**，等出现有出处的治理 / 审计材料再开；
>   - 「**基模能力变强后，垂类 SFT / RL 的边际价值是否被抹平**」（`finetuning_sft_rlhf_interview.md`）——与既有 `{#p1-finetune-vs-rag-vs-prompt}`（微调 vs RAG vs prompt 的场景取舍）**同域**，属更锐的一层而非新对象 → **不另立题**，可作该题追问扩展；
>   - 「**知识库增量更新：哪些 chunk 失效、跨文件引用怎么同步**」（RAG 八股 #6，12 篇频次；`rag_hardest_parts_interview.md`）——既有 `{#p0-rag-doc-parse-index-pipeline}` 已含「内容指纹与增量更新」，属**同域** → **不另立题**；
>   - 「**Query Rewrite / HyDE / Step-back Prompting**」（RAG 八股 #15，4 篇）——沿用 **2026-10-30 的判定**：与既有 `{#p0-rag-recall-quality-rerank}` 同族（都属于「召回后如何改善」）→ **不另立题**；
>   - 「**多 Agent 的工具挂载范围按角色裁剪**」——本轮**已作为 Q4 的组成部分**收录（「工具挂载范围本身是设计变量」），**不另立题**；
>   - 「**主流 coding agent 的元工具（Read / Edit / Bash）设计差异对比**」（`0d7eda07a0e74cac81e83d9e5554b9b8` 附带的「窝真的是个彩笔」面经；`claude_code_deep_dive.md`）——`DSH` / `Pi` 两个产品**没有可核的官方文档入口**，L0 不足 → **不录**；
>   - 「**Harness 在 5000 个任务上的一夜之间评测设计**」——与既有 `{#p1-ai-eval-benchmark}` / `{#p1-multi-agent-stability-evaluation}` 同族 → **不另立题**。
> - **下一轮选题建议**：①**优先抓全文那 35 个未开采牛客帖**（本轮已定位 id，但未抓全文；按坑 87 仍应「预览选题 → 只抓 2~3 篇」）；②**`llm-master` 剩余未精读文件**（`rag_interview.md` 46 条、`agent_skill_interview.md` 34 条、`agent_harness_observability_interview.md` 33 条、`finetuning_sft_rlhf_interview.md` 27 条、`multi_agent_harness_interview.md` 27 条、`bytedance_fanqie_agent_intern_interview.md` 22 条、`claude_code_context_window_interview.md` 19 条、`spec_driven_development_interview.md` 17 条等）；③**淘天二面 #23~#29 的失败恢复与并行调度簇**（局部重规划 vs 整条重跑、步骤级结果校验）；④**「Agent 出事故责任归属」等拿到 L0 再开**；⑤`mianjing.json` 差集仍恒为空，**不要再据此下「无新帖」结论**。

> **2026-11-20 开采记录（牛客搜索页第五轮：换关键词 + 70 秒间隔重试恢复全文 + MCP 规范 server/transport 侧取证）**：本轮出题 **3 道**——**既有接口工具化的 MCP 工具契约**、**MCP 服务端单 JSON 与 SSE 流的响应模式选型**、**Agent 长任务状态的一致性等级与分级兜底**。
> - **三条通道的枯竭状态（按 SKILL.md 坑 64 逐条核实）**：
>   - **语料池差集**：`mianjing.json` 仍停在 **2026-10-20**（385 条 / 14 个 distinct post id 全部开采过），**差集恒为空，不能据此推断「没有新帖」**；
>   - **镜像通道**：34 个仓已刷新，关键 L0 仓均为 **2026-11-18~19**（`specification` / `whatwg-html` / `vercel-ai` 11-19、`openai-agents-python` 11-18）；**L2 题库仓仍无新增 AI 考点**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；**MCP 规范最新已发布版本仍是 2026-07-28**（`draft/` 只是未发布变更，见坑 90）；
>   - **站点搜索通道**：**本轮唯一有效通道**——10 组关键词里 5 组被频控成 6KB 骨架页，成功 5 组共得 **17 个 distinct post id（全部此前从未开采）**，其中 AI/Agent 相关约 8 个。
> - **本轮牛客帖（L2 一线出处）**：
>   · `nowcoder.com/feed/main/detail/a0306a045d594b02b63fb0654d517901`（**淘天 AI 应用开发 Agent 岗一面**，22 题）→ **开出「既有接口工具化的 MCP 工具契约」一题**（#7 Choice 接口封装成 MCP 工具的标准化接口设计与兼容性挑战、#8 出参入参定义、#9 无 MCP 时的工具调用流程、#10 MCP 的缺点与挑战）；另 #5/#6 State 全局管理与 Checkpoint 分配、#18~#20 Checkpoint 持久化与断线恢复**判定与既有题同族未录**；
>   · `nowcoder.com/feed/main/detail/1bc42e6a35b34113a9dff3c7ab54ed21`（**字节跳动中国交易与广告岗面经**，11.8KB）→ **开出「MCP 响应模式选型」与「长任务状态一致性等级」两题**（#18 前后端异步链路状态不一致与一致性等级、#23 Agent 流式长任务的 HTTP 轮询 / WS / SSE 选型、#58 流式输出 vs 完整返回对 QPS / 带宽 / 渲染 / 体验 / 故障感知的影响）；
>   · `nowcoder.com/feed/main/detail/53ccfc01dc7647819cc67c7b628edf98`（**快手商业化效果营销一二面**，8.7KB）→ **MCP 工具化的一线佐证**（入参字段与日期范围怎么传、自然语言还是结构化参数、鉴权 / 字段解析 / 调用原接口 / 结果返回如何分层设计、分页归属、报表数据量很大时如何分页 / 游标查询 / 结果降级）；**该帖的 EasyExcel 流式读取 / 合并单元格 / 公式重算属纯 Java 业务题，与本库定位不符，未录**；
>   · `nowcoder.com/feed/main/detail/3d554c6d99e74bbaa673fa9c39e9d113`（**字节 Agent 全栈一面**，本轮 3 轮 70 秒间隔重试仍只拿到 925 字节）→ 题面取自**搜索页预览**（「增量流式输出会出现哪些问题？」「MCP / Skills 了解程度」「流式渲染怎么做」），**结论与既有两题同族，未单独出题**；
>   · `nowcoder.com/feed/main/detail/61fada0801334895a8eb8e96c9cb9291`（**淘天 AI Agent 一面（另一帖）**）→ **与 `a0306a04` 是同一场面试**，题号清单与追问清单互补，**两个 id 都要记账**（坑 89）。
> - **本轮 L0 核验（全部走 MCP 2026-07-28 规范原文与官方文档页，未凭记忆写）**：
>   - **MCP 规范 `server/tools.mdx`**：`inputSchema` / `outputSchema` 是 JSON Schema（默认 2020-12）、`structuredContent` 是 server-produced data、**工具名唯一性只在单个 server 内**（聚合多 server 的客户端 SHOULD 做前缀去歧义，serverInfo 的 name 不保证唯一）、**协议错误走 JSON-RPC `error` / 工具执行错误走 `isError: true` 且客户端 SHOULD 交给模型自纠**、Security Considerations（服务端 MUST 校验输入 / 访问控制 / 限流 / 清洗输出）；
>   - **MCP 规范 `server/utilities/pagination.mdx`**：游标分页**只覆盖四个 list 操作**，`tools/call` **没有游标字段**，页大小由服务端决定、客户端 MUST NOT 假设固定页大小（→ 坑 88）；
>   - **MCP 规范 `basic/transports/streamable-http.mdx`**：**逐请求**在单 JSON 与 SSE 流之间选择、客户端 MUST 同时支持两者、**关闭 SSE 响应流即取消该请求**、**不支持 `Last-Event-ID` 续传**、SSE 应带 `X-Accel-Buffering: no`、最终响应 SHOULD 终止流、`subscriptions/listen` 提供长连接通知；
>   - **MCP 规范 `basic/patterns/cancellation.mdx`**：断连即取消（stdio 才发 `notifications/cancelled`）、**收到 progress 可重置超时时钟但 SHOULD always enforce a maximum timeout**、**取消与响应存在竞态，客户端 SHOULD 忽略已取消请求的后续响应**。
>   - **新增的版本基线行**（`contributors/authoritative-sources.md`）：**MCP 工具契约与既有接口工具化**、**MCP Streamable HTTP 响应模式与取消语义**、**Agent 长任务状态一致性等级**。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**多 Agent 的 State 全局管理与 Checkpoint 分配机制**」（淘天 #5/#6）——与既有 `{#p0-agent-state-recovery-resume}`（状态外置 / 断点粒度 / 幂等 / 乐观并发 CAS / 事件日志投影 / fencing token）与 `{#p0-multi-agent-conflict-resolution}`（调度冲突用乐观并发或悲观锁）**同族**，「状态竞争」在既有题里已由 CAS + 事件日志覆盖 → **不另立题**，可作既有题的追问扩展；
>   - 「**多级故障的分层降级、灰度兜底与无感知容错**」（字节 #24）——与既有 `{#p0-agent-retry-storm-backoff}`（退避 + 熔断）、`{#p0-agent-timeout-and-user-interrupt}`（超时预算）**同族** → **不录**；
>   - 「**Tool / Skill / MCP 三层职责的三维拆解**」（字节 #19/#45）——与既有 `{#p0-agent-extension-mechanisms}`（扩展手段体系）**同族** → **不录**；
>   - 「**跨模型工具调用 / 结构化输出的兼容层**」（2026-11-11 遗留）——**本轮仍未补 L0**（需逐条核 DeepSeek / Qwen / Anthropic 三家官方 API 文档的 schema 子集、`tool_choice` 形态、并行上限、参数类型强制的失败表现）→ **继续 defer**；
>   - 「**PDF 扫描件与 OCR、表格结构化提取的技术难点**」（淘天 #3）——已被既有 `{#p0-rag-doc-parse-index-pipeline}` 覆盖（2026-11-15 批次已判定）→ **不录**；
>   - 「**子任务失败（数据为空）时整个工作流的重试与降级**」（淘天 #15）——已被既有重试风暴题 + 多 Agent 冲突题覆盖 → **不录**。
> - **下一轮选题建议**：①**继续用牛客搜索页换关键词**（本轮有效的是「Agent 工具调用 兼容性」「MCP 工具 封装 流式」「多 Agent 死锁 通信」；**重试间隔务必拉到 70 秒以上**，见坑 89）；②**`llm-master` 的 `docs/interview/llm/` 剩余未精读文件**（`rag_interview.md` 46 条、`agent_skill_interview.md` 34 条、`agent_harness_observability_interview.md` 33 条、`finetuning_sft_rlhf_interview.md` 27 条、`multi_agent_harness_interview.md` 27 条、`bytedance_fanqie_agent_intern_interview.md` 22 条、`claude_code_context_window_interview.md` 19 条、`spec_driven_development_interview.md` 17 条等）——**连续三轮只开了其中一部分，这是目前体量最大的未开采 L2 源**；③**补「跨模型工具调用兼容层」的 L0**；④**「Agent 出事故责任归属」等拿到 L0 再开**；⑤`mianjing.json` 差集仍恒为空，**不要再据此下「无新帖」结论**；⑥**牛客搜索页未开采 id 仍有 8 个**（`3d554c6d` / `61fada08` / `bb69ac95` / `fdba40c8` / `91aec19e` / `0d226871` / `5701f5af` / `8c4af551`），其中 `fdba40c8`「MCP 和 Skills 有什么区别」、`5701f5af`（汽车之家二面，SSE 流式输出）、`8c4af551`（字节前端一面）待下一轮核。

> **2026-11-26 开采记录（牛客搜索页第六轮：4 组关键词全命中 + `llm-master` 未开采文件 + MCP 扩展仓取证）**：本轮出题 **3 道** + **1 道既有题追问增强**——**MCP tasks 扩展与长耗时工具的异步执行**、**MoE 推理部署的 EP/TP 切分**、**LightRAG 双层图谱与增量更新**，并给既有的 `{#p0-model-routing-fallback}` 补上「追问 4：路由器本身怎么训练、冷启动没有标注数据怎么办」。
> - **三条通道的状态（坑 64 要求分别写清）**：
>   - ① **语料池差集**：`mianjing.json` **于 2026-11-19 更新过**（不再是停更状态），现有 **416 条 / 16 个 distinct post id**（上一轮记录为 385 条 / 14 个）。其中 **`bed0467d91c2473e821509cd89229954` 与 `875341004021297152` 为新增 id**（均为京东），但**这批新增记录的 `question` 字段为空**，**没有可用题面** → **语料池通道本轮「有效但无新题面」**，不是「差集为空」也不是「用尽」。
>   - ② **镜像 / 站点通道**：L2 题库仓**连续多轮无新增**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；L0 关键仓健康（`specification` 2026-11-19、`whatwg-html` 2026-11-19、`vercel-ai` 2026-11-19、`openai-agents-python` 2026-11-18）。
>   - ③ **站点搜索通道（本轮唯一有效通道）**：**4 组关键词全部命中**（无骨架页），并集 **37 个 distinct post id**，其中 **32 个从未开采**。注意坑 77——**id 集合跨关键词大量重叠，逐关键词计数会高估**。
> - **本轮开采并录题的出处**：
>   - `nowcoder.com/feed/main/detail/eccda50b085b44b0852c580c68a871b9`（**途游 Agent 二面**，广州，27 届校招）→ **开出「MCP tasks 扩展与长耗时工具的异步执行」一题**（第 5 题原文：「在 ReAct Agent 调用外部工具时，如果工具服务启动较慢（例如 Pod 启动耗时），应该采用同步调用还是异步调用？如果采用异步方案，后台任务和结果回调如何实现？」）。该帖另含 **#6~#9 多模态 RAG**、**#15/#16 IVF 参数**、**#10~#13 RAG 评估与耗时统计** 四簇线索 → **除 IVF 可作既有题追问外，其余三簇记入缺口表**。
>   - `nowcoder.com/feed/main/detail/457067bffbfe47998e9c70ef626acdcc`（**京东大模型推理算法一面二面**）→ **开出「MoE 推理部署的 EP/TP 切分」一题**（题面含「DeepSeek-MoE 部署 EP TP 部署优劣对比」）。⚠️ **该帖正文两轮抓取均未抽取到（185 / 229 字节），题面取自牛客搜索页预览**（坑 89 再验证：**抓不到全文不等于选题作废**）。
>   - `llm-master` 仓 `docs/interview/llm/graphrag_interview.md`（L2，GitHub raw）→ **开出「LightRAG 双层图谱与增量更新」一题**（「LightRAG 和 GraphRAG 区别？「LightRAG 是什么？和 GraphRAG 有什么区别？为什么会有 LightRAG？」）。⚠️ **该 L2 文件把作者单位写成「港大数据科学实验室（HKUDS）」，与论文署名（北京邮电大学香港）不符——已按论文为准写进题目，并在「常见误区」里点名**。
> - **L0 取证的两处关键动作**：
>   - **MCP tasks 扩展的正文在独立仓 `modelcontextprotocol/ext-tasks`**（不在 `specification` 主仓，主仓里只有 2025-11-25 的实验版 `tasks/result`，语义相反）→ **新坑 93**。
>   - **`Result.resultType` 的兼容规则「字段缺失即当作 `complete`」** → **新坑 94**（判别方向写反会把老服务端的每个结果都误判成待轮询任务）。
> - **`llm-master` 的新抽取形态**：这批文件里**部分**带 frontmatter 的结构化 `faq:` 列表（`- q: "..."` / `- a: "..."`），坑 72 的问句抽法对 5 个文件**全部返回 0 条** → **新坑 92**（先看 frontmatter 有没有 faq，再决定用哪种抽法）。
> - **本轮判定为「有价值但未录」的候选**：多模态 RAG 的跨模态同库干扰与大文件/长视频切片（缺 L0）、vLLM 的 chunked batching（缺 L0 且与既有 vLLM 题同族）、多轮 Prompt 拼装顺序（与 Prompt Caching 题同域）、子 Agent 上下文边界（与扩展机制题同域）、多 Agent 通信结果的可验证性（与交接消息契约题同域）——**全部记入上方缺口表**，本轮不硬凑。
> - **下一轮选题建议**：①**给「多模态 RAG 检索侧」补 L0**（跨模态向量空间的度量一致性、异构向量混索引的处置），补到即可开题；②**给 vLLM chunked prefill 补官方文档 L0**，补到即可并入 vLLM 题的追问；③**继续挖 `llm-master` 剩余未开采文件**——本轮确认仍可开采的有 `agent_framework_comparison.md`（30KB）、`transformer_interview.md`（25KB）、`graph_engineering_interview.md`（21KB）、`vibe_coding_interview.md`（23KB）、`ai_enhanced_development_openspec_superpowers_gstack.md`（19KB）、`agent_hallucination_control_interview.md`（18KB）、`agent_drift_hallucination_interview.md`（14KB）、`agent_hybrid_routing_interview.md`（13KB）；④**MCP 扩展仓 `ext-tasks` 的 `typescript/` 目录**（`client/execution.md`、`client/input-and-recovery.md` 等）本轮未读，是异步工具客户端实现的 L0 来源。

> **2026-11-27 开采记录（牛客搜索页第七轮：12 组关键词 + `llm-master` 7 个未开采文件 + Claude Code / OpenAI 官方文档取证）**：本轮出题 **3 道**——**Claude Code 权限规则求值与六种权限模式**、**自建 Agent 评测集的构造与过拟合判据**、**多跳检索的迭代检索与查询分解**。
> - **三条通道的状态（坑 64 要求分别写清）**：
>   - ① **语料池差集**：`mianjing.json` **仍停在 2026-11-19 的 416 条 / 16 个 distinct post id**，**差集恒为空，不能据此推断「没有新帖」**；
>   - ② **镜像 / 站点通道**：L0 关键仓健康（`specification` 2026-11-24；`vite` / `rspack` / `rolldown` / `nextjs` / `biome` / `solid` / `svelte` / `wasm-spec` / `whatwg-html` / `vercel-ai` / `universe` 均 **2026-11-26**；`openai-agents-python` 2026-11-25；`signals` 2026-11-18；`proposals` 2026-10-14）；L2 题库仓**连续多轮无新增**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；
>   - ③ **站点搜索通道（本轮唯一有效通道）**：**12 组关键词**，成功页 256~289KB、频控页 6KB 骨架；共得 **38 个 distinct post id，其中 36 个从未开采**。⚠️ 坑 77 再验证——**id 集合跨关键词大量重叠，逐关键词计数会高估**。
> - **本轮开采并录题的出处**：
>   - `nowcoder.com/feed/main/detail/1a1b6af64ee440ffb7919636cacd803a`（**网易有道 agent 凉经**，4345 字节，全文抓到）→ **开出「多跳检索与查询分解」一题**（一面——多跳检索怎么处理；为什么选择用 RAG 做 Agent 记忆模块）。⚠️ **该帖重试到第 2 次才拿到全文**（坑 89 再验证：**25~32 秒间隔不够，间隔必须拉到 70 秒以上**）；
>   - `nowcoder.com/feed/main/detail/71da2b6d8a7b481bb1fa7eacd075281f`（**字节一面**，3410 字节，全文抓到）→ **「混合检索是并行检索还是有先后顺序」**这条候选线索（与既有 Rerank 题同族，本轮**未录**）；
>   - `nowcoder.com/feed/main/detail/4342f2fc67e1415bad22b2c3cd3b4819`（**携程一面｜Agent 项目连环拷打**）→ **「怎么量化评估 Agent 输出结果的好坏」+「正向样本 good case 和错误 bad case，会不会回流到数据集做迭代」** → **开出「自建 Agent 评测集的构造与过拟合判据」一题**；
>   - `nowcoder.com/feed/main/detail/6468c9ab07664b15901a3470fad6115f`（**上海某独角兽小厂-AI 全栈开发面经**）→ **「项目的评测数据集是怎么构建的？」** → 同一题的**第二处独立 L2 出处**；
>   - `nowcoder.com/feed/main/detail/122d1a985de74181b71126282b95c690`（**Agent 面试题（自己总结版）**）→ **「Agent 的工具调用权限应该由谁判断？为什么不能交给模型决定？」** → **开出「Claude Code 权限规则求值与六种权限模式」一题**的 L2 线索；
>   - `llm-master` 仓 `docs/interview/llm/claude_code_deep_dive.md`（L2，41KB）→ **「Claude Code 的权限模型是怎么设计的？deny、ask、allow 的优先级怎么排？AI 编程工具最大的安全风险是什么？」** → 上一题的**第二处独立 L2 出处**。
> - **本轮 L0 取证（全部走官方原文，未凭记忆写）**：
>   - **Claude Code `permissions.md`**（94.8KB）：规则按 **deny → ask → allow** 顺序求值、**第一条命中即定结果、具体程度不改变顺序**；**裸工具名 deny 把工具从模型上下文整体移除**、带 spec 的 deny 只拦截调用；**规则由 Claude Code 执行而非模型**（提示词 / `CLAUDE.md` 里的约束只影响模型意图）；`PreToolUse` hook **不能放宽** deny / ask，**阻断型 hook（退出码 2）优先于 allow 规则**；
>   - **Claude Code `permission-modes.md`**（121.9KB）：**六种权限模式** `default` / `acceptEdits` / `plan` / `auto` / `dontAsk` / `bypassPermissions`；**`auto` 用后台分类器**代替人工确认并**默认拦截**破坏性动作；**`bypassPermissions` 也不自动批准关键路径删除**；**批准的持久化范围**（Bash / WebFetch 按仓库落 `.claude/settings.local.json`，文件修改类只到会话结束）；
>   - **OpenAI `platform.openai.com/docs/guides/evals.md`**（33.7KB）：评测三步法、`testing_criteria` 与 grader 的对应关系、**`correct_label` 作为人工提供的 ground truth**。
> - **arXiv 批量核 `citation_title`（坑 42 / 56）**：**2212.10509 = IRCoT** ✓、**2210.03350 = Self-Ask** ✓、**2212.10496 = HyDE** ✓、**2303.07678 = Query2doc** ✓、**2305.14283 = Query Rewriting for RAG** ✓。⚠️ **凭记忆写的 `2210.02450` / `2107.11400` / `2211.12533` 三条核出来是无关论文，已弃用**——**Self-Ask 是按标题 API 反查得到 `2210.03350`**（坑 96）。
> - **本轮新增的版本基线行**（`contributors/authoritative-sources.md`）：**Claude Code 权限规则与权限模式**；同时把 **Vite 更新到 8.4.0、Rspack 更新到 2.3.4**（2026-11-26 核对，镜像内 `packages/*/package.json` 实读）。**MCP 版本不变**——`repos/specification/docs/specification/` 下的 `draft/` **不是版本号**（坑 90），最新已发布仍是 **2026-07-28**。
> - **本轮题面里的代码示例全部实跑**（坑 81：lint / spec-audit / build 对代码语义零检查）：三段 TypeScript 用 **Node 24 原生类型剥离**逐字运行，并据此改掉自造代码的 **3 个 bug**（spec 前缀匹配过严导致 `npm publish` 落 no-match、只做精确查重漏掉近似重复、桥实体选中 query 里已有的「A 公司」且未加权导致迭代空转）。
> - **本轮新发现、尚未开采的 post id（31 个，下一轮优先，别重复开采）**：`6f7d91703483461495da26c62d6a08ae`、`503208fb6931491eb375218317467a56`、`969f6111a30e477ca30e1823b1a399e7`、`508d61746d7542de84312ca845a1f087`、`8de272e0772646f69f128fa6196c9ef5`、`87ccbe8787ba4656ab3a61b2509e2b73`、`8d5aa7aa71b247ba9d5ee7205b43d3c1`、`c325a58591c44b42919f2a4984ed12b8`、`ac8e7fd8302549cbb8a959b8b914128f`、`48d2ed02a62741068d98a117b6f85518`、`77660a0c109d42f89001980a8f94c1a6`、`0fabdc17ea3e43e881d516745c148327`、`53542e2dcfd44b1d84b0ae55b4fc1b35`、`554bdcc695ae42f8b0d78e3c44dd17d5`、`f3a38b6580714965bfeac1cadeadabe9`、`9228de1147344794bae19138a8592963`、`b9920496f95f42b7ab379beac40afb47`、`2b58daeb9a3445c48e41ccbd7a30ee59`、`bd7018db5711464e95925f291a90d800`（与 `4342f2fc` 同场面试的**另一个 id**，坑 89：**同一场面试的两个 id 都要记账**）、`6445f05f25c24a6b9105c6688947260b`、`2f9a0b6dc0d34384b6c7f1719b6ed462`、`a3c614d1d2d04510ac4d876de2488794`、`1947c211ba714f31874b9c19fae9b969`、`f844a4ac20be44bc9b3f756bd0ebb84c`、`cd1bafa62c364fbbac5ddd82bbd8c122`、`066865138d224529ba82ee70fe87aefb`、`11e40634018b47a7974bf5c96605024c`、`07e0b0b1c4514a258ff7307a15491a09`、`69e209d77a4647b7896ef3fd835239b6`、`44f1ee2865c0404dbb15cec96e3ca939`、`14987a3289584fdc839c890dda51913a`。
> - **本轮 `llm-master` 开采**：本轮下载 **7 个此前未记录的文件**——`claude_code_deep_dive.md`（41KB，本轮**唯一成题**）、`20260506bytedance.md`（33KB）、`agent_framework_comparison.md`（30KB）、`production_agent_architecture_harness_org_talent.md`（27KB）、`loop_engineering_interview.md`（23KB）、`ai_enhanced_development_openspec_superpowers_gstack.md`（19KB）、`vibe_coding_backup_engineering.md`（14KB）。**按坑 92 先判 frontmatter 有没有 `faq:` 再抽正文**——这批文件**多数带结构化 `faq:`**，用坑 72 的问句抽法会返回 0 条。
> - **下一轮选题建议**：①**牛客搜索页继续换关键词**（本轮有效的是「Agent 记忆 多 Agent 协作」「Agent 评估 评测」「RAG 检索 召回 评测」；**重试间隔务必 70 秒以上**）；②**`llm-master` 剩余未开采文件**（`agent_framework_comparison.md` / `20260506bytedance.md` / `vibe_coding_backup_engineering.md` 本轮已下载但未成题）；③**给「多模态 RAG 检索侧」与「vLLM chunked prefill」补 L0**（跨轮遗留）；④**MCP 扩展仓 `ext-tasks` 的 `typescript/` 目录**本轮仍未读，是异步工具客户端实现的 L0 来源。

> **2026-11-30 开采记录（牛客搜索页第八轮：8 组关键词 + `llm-master` `company/` 子目录首次开采 + MCP 2026-07-28 规范与 Claude Code Skills 官方文档取证）**：本轮出题 **4 道**——**MCP 有状态工具的显式句柄**、**MCP 工具契约演进与兼容**、**Graph Engineering 控制图**、**Claude Code Skill 冲突审计与版本治理**。
> - **三条通道的状态（按坑 64 分开陈述，不合并成「无新题」）**：
>   - ① **语料池差集**：`mianjing.json` 停在 **2026-11-19**（416 条 / 16 个 distinct post id），**全部已开采 → 差集恒为空**。⚠️ **题面字段名是 `q` 不是 `question`**（坑 99）——第一次按 `question` 取会误判成「题面全空」。
>   - ② **镜像 / 站点通道**：34 仓刷新完成，L0 关键仓健康（`specification` / `rolldown` / `rspack` / `nextjs` / `biome` 均 **2026-11-29**；`gpuweb` / `openai-agents-python` / `vercel-ai` 2026-11-28；`vite` 2026-11-27）；L2 题库仓**仍无新增**（`interview-question` 2025-09-07、`front-end-interview-handbook` 2026-10-05）；**Agent Interview Hub 主站 `index.html` 仍是 1,356,052 字节，与 2026-11-05 记录逐字节一致 → 内容已枯竭**。
>   - ③ **站点搜索通道**（牛客搜索页）：**8 组关键词全部命中**，并集得 **30+ 个 distinct post id**；`gap-audit.py` 判技术类面经已覆盖 **237/401**，两个主题空白均为**已知误报**（`延时消息 / 内存态持久化`、`同域并发连接数`，坑 20）。
> - **本轮新建的通道**：`llm-master` 的 `docs/interview/llm/company/` **子目录（10 个文件）此前从未开采**（坑 100）——顶层 29 个文件早已反复开采，子目录才是本轮体量最大的 L2 来源。
> - **本轮 L2 一线出处（已抓到全文）**：`a50cde93…`（1 小时秒杀 agent 八股——工具与 mcp，20 问带频次）、`e4351ac7…`（后训练 / Agent 面试总结）、`f8e31804…`（10 道题工程短板）、`925738d5…`（米哈游 Agent 一面）；`724b6bc0…`（恒生电子 Graph Engineering）**仅抓到 245 字节正文，题面取自搜索页预览**（已记为缺口）。
> - **本轮 L0 取证（全部现场核对官方原文，未凭记忆写）**：
>   - **MCP 2026-07-28 规范**：`server/tools.mdx` 的 **Stateful Tools** 节（显式句柄 + 授权 / 不透明 / 生命周期 / 过期错误四条要求，**标注为 non-normative guidance**）、`changelog.mdx` 第 1 条（**SEP-2567 移除协议级 session 与 `Mcp-Session-Id`**）、`basic/versioning.mdx`（Modern / Legacy / Dual-era 三档、逐请求版本协商、`UnsupportedProtocolVersionError`）、`basic/transports/streamable-http.mdx`（`MCP-Protocol-Version` 头与 body `_meta` 必须一致，不一致回 **400 + `HeaderMismatch`**）、`basic/authorization/index.mdx`（HTTP SHOULD 遵循 / STDIO SHOULD NOT 遵循授权规范）。
>   - **LangChain 官方博客 `3-years-of-graph-engineering-with-langgraph`** 与 `drjoshcsimmons.com/…graph-engineering-phase`：Graph Engineering 的三个口径（**Loop 被降级到节点内部**、**节点要越无聊越好**、**判据是「什么时候不该上图」**）；官方性能说法在题面里**写成「官方声称」**，不冒充第三方复现。
>   - **Claude Code `code.claude.com/docs/en/skills.md`**（`/doctor prompt-audit` 查过时 / 冲突指令，**需 v2.1.283+**；`skillOverrides` 优先级；清单预算与描述长度上限）、**`agentskills.io/skill-creation/best-practices.md`**、**`evaluating-skills.md`**（两遍基线、改进时用**上一版快照**、blind A/B）。
> - **本轮题面里的代码示例全部实跑**（坑 103）：三段 TypeScript 机械剥离类型后逐字运行，**据此改掉 3 个自造 bug**（控制图 `run()` 死循环且 doc 任务误跑代码检索、Skill 冲突示例「优先级自动裁决」恒不触发、句柄示例「24h 不活动过期」与实现不符且鉴权判断是死代码）。
> - **本轮新增的版本基线行**（`contributors/authoritative-sources.md`）：**MCP 的无状态化与显式句柄**、**MCP 的版本协商与工具契约演进**、**Graph Engineering 与 Agent 控制图**、**Claude Code 的 Skill 冲突审计与版本治理**；表头核对日期追加 `2026-11-30`。**MCP 最新已发布版本仍是 2026-07-28**（`draft/` 不是版本号，坑 90）。
> - **下一轮选题建议**：①**牛客搜索页继续换关键词**（本轮 8 组全部命中，**间隔务必 70 秒以上**）；②**`llm-master` `company/` 子目录剩余文件**（本轮已全部下载，尚未逐篇精读）；③**补 L0**：跨模型工具兼容层、Agent 运行时自诊断（两条已记缺口表）；④**`llm-master` 顶层 12 个本轮新下载文件**（已下载但未精读）。

> **2026-12-02 开采记录（牛客搜索页第九轮：`/discuss/` 形态帖成主力 + `llm-master` `company/` 子目录精读 + OWASP LLM Top 10 官方取证）**：本轮出题 **3 道**——**Agent 安全评测集与发布门禁**、**RAG 文档级访问控制（权限感知检索）**、**代码 Agent 补丁的 base commit 与三方合并**。
> - **三条通道的状态（按坑 64 分开陈述，不合并成「无新题」）**：
>   - ① **语料池差集**：`mianjing.json` 仍停在 **2026-11-19**（416 条 / 16 个 distinct post id），**全部已开采 → 差集恒为空**。⚠️ 题面字段是 **`q`** 不是 `question`（坑 99）。
>   - ② **镜像 / 站点通道**：34 仓刷新完成（关键 L0 仓 `rolldown` / `rspack` / `vite` / `vercel-ai` / `openai-agents-python` / `biome` 均 2026-11-30，`specification` 2026-11-29）；**L2 题库仓仍无新增**（`interview-question` 停在 2025-09-07、`front-end-interview-handbook` 停在 2026-10-05）；**Agent Interview Hub 主站已多轮确认枯竭**，本轮不再复查。
>   - ③ **站点搜索通道（本轮唯一有效通道，且发现新形态）**：8 组关键词，**搜索页结果链接同时出现 `/feed/main/detail/<hex>` 与 `/discuss/<数字>` 两种形态**——本轮 253KB 的页面里前者 **0 次**、后者 **40 次**，只按旧形态抽会得到「0 条结果」的假象（**新坑 112**）。修正抽取器后，仅前两组关键词即得 **27 个从未开采的 distinct post id**。
> - **本轮开采并录题的出处**：
>   - `nowcoder.com/discuss/922990626327494656`（**科大讯飞 AI Agent研发-Harness 凉经**）→ **开出「Agent 安全评测集与发布门禁」一题**（原文「如何设计 Agent 的安全评测集：不能只测试显式的『忽略之前指令』，还要覆盖间接注入、工具描述污染、恶意文件、隐藏文本、数据外传、越权访问、危险代码执行和多轮诱导」）。
>   - `nowcoder.com/discuss/918818769655324672`（**阿里 Agent开发 一面**）+ `nowcoder.com/discuss/918809114392657920`（**迅雷 服务端开发(AI) 一面**）+ `nowcoder.com/discuss/916878230575906816`（**agent面经-Agent 评测、测试与可观测性**）+ `nowcoder.com/discuss/919595418265059328`（**影石创新 AI Agent 一面**）+ `nowcoder.com/discuss/938089396115345408`（**信锐网科 AI应用开发 秋招二面**）→ 同一考点的**五条独立 L2 印证**：「评测时同时检查最终结论和执行过程，防止模型通过危险操作获得更高准确率」「越权调用率 / 无证据结论率 / 危险动作率 / 关键任务成功率属硬门禁，任一超阈值都不能发布」「安全不变量失败时，即使总分很高也不能发布」「测试维度含正常 / 边界 / 歧义 / 恶意输入 / 工具异常 / 版本回归」。
>   - `llm-master` 的 `company/20261015alibaba_qianwen_rag_interview.md`（**阿里千问 RAG 面经**）+ `nowcoder.com/discuss/950800001213464576`（**AI Agent 高频工程 80 问**）→ **开出「RAG 文档级访问控制」一题**（「私人RAG项目一定要做访问控制吗？」「按身份过滤文档」）。
>   - `nowcoder.com/discuss/927647760927424512`（**字节 AI全栈(物流) 秋招 一面**）→ **开出「代码 Agent 补丁的 base commit 与三方合并」一题**（原文「Agent 补丁生成 → 记录 base commit → 获取目标分支最新版本 → 三方合并 → 依赖影响分析 → 增量测试 → 全量门禁」）。
> - **本轮 L0 取证（全部现场核对官方原文，未凭记忆写）**：
>   - **OWASP Top 10 for LLM Applications 2025 版**：LLM01 列九类攻击形态，缓解第 7 条 = **"Conduct adversarial testing and attack simulations"**；LLM08 缓解第 1 条 = **fine-grained access controls + permission-aware 向量库 + 逻辑与访问分区**，Scenario #1 = **白字隐藏文本简历投毒**、Scenario #2 = **多租户跨组泄露**。⚠️ **URL slug 带年份后缀**（`llm082025-vector-and-embedding-weaknesses`），**只有 LLM01 不带**，猜 URL 会 404（**新坑 114**）；另有官方仓 raw md 通道。
>   - **Qdrant 多租户三档**（独立分片 / payload 分区 / 分档混合）+ **Weaviate 每租户独立分片** + **PostgreSQL 行级安全**（**default-deny**、**owner 通常不受策略约束**）。
>   - **Claude Code `tools-reference.md` 的 Edit 工具契约**（精确替换 / Read-before-edit 且 `PARTIAL view` 不算 / Match 一个空白差异即 miss / Uniqueness）。
>   - **`git apply --3way`** 的前提（补丁记录 blob 身份且本地可取）+ **`git merge-base`**（最佳公共祖先、**可能多个 merge base**）。
> - **本轮题面里的代码示例全部实跑**（坑 81 / 103 / 107 / **115**）：三段 TypeScript 用 Node 24 原生类型剥离逐字运行。**其中第一版「前过滤 vs 后过滤」的夹具构错了**（恰好只有 1 个块可见，两种实现结果相同 → 证明不了差异），改夹具（6 个更高分无权块 + 3 个有权块）后差异显现：**topK=3 与 5 时后过滤都是 0 条、前过滤稳定 3 条，topK=10 时后过滤才补回**——由此得出「后过滤会吃掉召回、超取没有上界保证」这条结论（**新坑 115**）。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**Agent 的工具描述 / 工具注册表本身是不是可信边界**」（科大讯飞：动态发现带来「工具描述不可信、权限边界模糊」）——与既有 `{#p0-mcp-progressive-tool-discovery}`（描述膨胀）与 `{#p1-agent-credential-isolation-tool-authz}`（授权在执行层）**同族** → 不录。
>   - 「**端侧 Agent 的系统权限隔离**」（OPPO 一面：相机 / 定位 / 文件 / 蓝牙 / 通知各自封装成独立工具并声明权限、数据范围与风险等级）——与既有 `{#p1-agent-credential-isolation-tool-authz}` **同域** → 不录。
>   - 「**可回放可审计的 Agent 执行记录 / 事件溯源**」（科大讯飞）——「事件溯源」全库 0 命中，但既有 `{#p0-agent-state-recovery-resume}` 已含**事件日志投影** → **同族**，不另立题。
>   - 「**用大模型做意图分类算不算完整 Agent**」「**AI 生成的代码怎么证明能用**」「**没有人工审核怎么提高可靠性**」「**怎么证明某项改动影响了业务指标**」「**长任务跑二三十步怎么判断没偏离目标**」「**Agent Trace 该记录哪些字段**」——分别与既有 `{#p0-agent-autonomy-vs-workflow-orchestration}`、`{#p0-ai-coding-quality-gate}`、`{#p0-agent-hitl-guardrail}`、`{#p1-agent-eval-set-construction-overfitting}`、`{#p0-long-task-context-decay-drift}`、`{#p1-llm-observability-tracing-genai-semconv}` **同域或同族** → 均不录。
> - **本轮新发现、尚未开采的 post id（81 个，下一轮优先，别重复开采）**：`353157518547427328`、`45d05022cea1403f8002fe53f513abf8`、`54322734241a41bfb089b177abc4b29f`、`720063376319094784`、`778224139764084736`、`880841659733311488`、`882634966025175040`、`904160038191755264`、`906102877850980352`、`906361801430921216`、`906568231626756096`、`907317813856038912`、`908864569710215168`、`909571129478512640`、`910251694045298688`、`913430431951818752`、`915340186660110336`、`915356320134356992`、`916429598282244096`、`916828831602728960`、`916878230575906816`、`916878750862573568`、`917349005477052416`、`917530373293105152`、`918809114392657920`、`918818769655324672`、`919262344893464576`、`919595418265059328`、`920075216078786560`、`921901906601988096`、`922261409214234624`、`922460251717128192`、`922643334898647040`、`922990626327494656`、`922992248520724480`、`922993565750263808`、`924039236666261504`、`924414068352393216`、`926151771779600384`、`926223568193454080`、`926232883432296448`、`926970454294659072`、`927156901626810368`、`927505226376937472`、`927641487448313856`、`927647760927424512`、`927661962085822464`、`927944523437674496`、`928008295120404480`、`928010401088831488`、`928022073266442240`、`928763462589612032`、`929667940314542080`、`930179354724691968`、`930183098015182848`、`930748911277309952`、`930749378355003392`、`931516614325854208`、`932571081859170304`、`933730597812334592`、`933731739082510336`、`933733520864706560`、`934254955836297216`、`938087969317982208`、`938089396115345408`、`938174747332956160`、`938177784713584640`、`938536238577893376`、`939609611051585536`、`940040254214389760`、`941018024142819328`、`942742180018376704`、`942742943721349120`、`942760487782043648`、`945291177228587008`、`948977048326774784`、`949277290540625920`、`950796586802479104`、`950800001213464576`、`e6137fa316b741c8a1541d790bccfbfa`、`f08229ff8cd849e38af3f9b5e0141e57`。
>   - ⚠️ **本轮修正了抽取器（坑 112）**：搜索页结果链接**同时存在 `/feed/main/detail/<hex>` 与 `/discuss/<数字>` 两种形态**，只按前者抽会得到「0 条结果」的假象；修正后本轮 8 组关键词共得 **81 个 distinct post id**（其中绝大多数从未开采）。**这批 id 是下一轮的主要弹药。**
> - **下一轮选题建议**：①**牛客搜索页继续用新关键词**（本轮有效的是「Agent 工具 描述 设计 规范」「Agent 评测 回归 门禁 准确率」，**务必用修正后的双形态抽取器**，坑 112）；②**`llm-master` 的 `company/` 子目录**本轮已逐篇精读 6 个文件（淘天 / 理想 / 千问 / 美团校招 / 字节番茄 / 小红书），**剩余文件与顶层 12 个未精读文件仍可开采**；③**补「多模态 RAG 检索侧跨模态同库干扰」与「vLLM chunked prefill」的 L0**（跨轮遗留缺口）；④**补「跨模型工具兼容层」与「Agent 运行时自诊断」的 L0**（跨轮遗留缺口）。

| **SSE / 流式响应的背压与流控**（模型生成快于用户阅读时的有界缓冲、丢弃策略、语义边界切分、代理缓冲） | **2026-12-03 首次采到一线出处**（牛客 `e2d7d87cab1c41c6a70d9eef166ec1c1` 阿里集团后端/agent开发一面：「不同模型返回速度不一致，或者下游客户端消费很慢，SSE 怎么做背压？」「大流量下如何平滑流量，防止 Agent 或网关内存被打爆？」）；全库 `背压` 仅 1 处命中且在**沙箱资源池**语境（非流式背压）、`流控` / `消费慢` / `内存被打爆` 均 **0 命中** | **2026-12-03 已录**：新题 `{#p1-sse-streaming-backpressure-flow-control}`；L0 = WHATWG Streams 标准（backpressure 反向传播、`desiredSize` / `highWaterMark` / queuing strategy）+ WHATWG HTML SSE 规范（`id` 续传、`retry:`、**HTTP 204 停止重连**、代理缓冲要求） | 不用录 |
| **RAG 检索侧指标的口径与陷阱**（Context Precision vs Context Recall、排序敏感性、分母依赖人工标注） | **2026-12-03 首次采到一线出处**（牛客 `956575951788244992` 小红书 Agent 平台研发实习：「我用 RAGAS 时不会只盯着一个总分，通常会结合任务类型看 Faithfulness、Answer Relevancy、Context Precision 和 Context Recall」+ 牛客 `957646394792120320` / `952586760465207296`「两路混合检索的结果是基于什么融合的 / 评测集怎么建」）；全库 `RAGAS` / `Context Precision` / `Context Recall` 均 **0 命中**，既有 `{#p1-ai-eval-benchmark}` 讲的是**评测体系怎么搭**（三大支柱），**不讲具体检索指标的口径** | **2026-12-03 已录**：新题 `{#p1-rag-context-precision-recall-metric-semantics}`；L0 = Ragas 官方文档（`Context Recall` 集合口径 / `Context Precision@K` 累积加权公式 / `NonLLM*` 与 `IDBased*` 变体 / `Faithfulness` 两步法与 HHEM-2.1-Open / `Answer Relevancy` 反推问题法与余弦范围提醒） | 不用录 |
| **AI 代码审查的合并判定**（测试通过 ≠ 可合并、severity 分级、check run 结论、人工门禁不可替代） | **2026-12-03 首次采到一线出处**（牛客 `e5abd2dc95934bf58177525b5736f290` 科大讯飞后端/agent开发一面：「AI 生成的代码通过测试后，怎样判断是否可以合并？」「AI 生成点赞接口和全通过的测试，只有半小时评审，优先检查什么？」，并写明「**即使 AI 生成的代码和测试都通过，也要判断是否可以合并，尤其检查并发、幂等和一致性风险**」）；第二处 L2 = `llm-master` 的 `company/20260818alibaba_taotian_agent_interview.md`（淘天 40KB）；全库 `可以合并` / `合并门禁` **0 命中**，既有 `{#p0-ai-coding-quality-gate}` 讲**门禁本身怎么建**（四层纵深防御）、既有追问 1 讲**虚假全绿单测** | **2026-12-03 已录**：新题 `{#p1-ai-code-review-merge-decision-criteria}`；L0 = Claude Code 官方 `code-review.md`（四阶段 Find → **Verify** → Rank → Post；**review 不 approve 不 block**；**check run 结论 neutral、GitHub 计为 passing**；**不构建不运行**；**零发现 ≠ 无问题**）+ `code-review-pull-requests.md`（severity 三档 **Important / Nit / Pre-existing**、severity counts 在 **Details 最后一行**的 HTML 注释 JSON）+ `approvals-github-rules.md`（**要求一个不是作者的人批准**、**machine user 也算 person**、**classifier 可被 PR 正文引导**） | 不用录 |
| **本体化建模 vs CLI + Skill 两条路线**（本体 / Action 如何定义、如何关联底层能力、Action 粒度） | **2026-12-03 采到三处一线问法**（字节三面「本体化建模与『CLI 加 Skill』两种方式的对比」、科大讯飞「DDD、本体建模和工具能力开放，分别解决什么问题」、淘天「本地代码库构建成了知识库吗？」）；全库 `ontology` **0 命中**、`本体` 仅 1 处无关命中 | **仍不录**——**缺 L0**：本体建模在公开语料里**语义不统一**（不同厂商定义不同），拿不到官方原文就只能自拟分层，违反「L0 取证」纪律。**留待官方出统一口径再评估** |
| **Agent 主动推送消息**（服务端主动发起、非一问一答的推送机制） | **2026-12-03 采到一线问法**（牛客 `2f4e4cde4e524a16aae5f55a89c49273` 小厂 agent 开发实习：「在这类 Agent 中，『主动给用户推送消息』（而非传统的一问一答）机制通常是如何实现的？」）；全库 `主动推送` 的 3 处命中全在 MCP subscriptions 语境、`服务端推送` **0 命中** | **本轮不录**——**缺 L0**：各家推送通道（Web Push / SSE 订阅 / 移动推送）差异大，**没有统一官方口径**，自拟一套分层会是虚构。**与既有 MCP `subscriptions/listen` 题相邻但不是同一层**（那是协议内变更推送，这是产品形态的主动触达） |

---

> **2026-12-03 开采记录（牛客搜索页第十轮：6 组关键词 + `llm-master` `company/` 子目录精读 + WHATWG Streams / Ragas / Claude Code 官方取证）**：本轮出题 **3 道**——**SSE 流式背压与流控**、**RAG 检索侧指标口径（Context Precision / Context Recall）**、**AI 代码审查的合并判定（severity 分级与门禁）**。
> - **三条通道的状态（按坑 64 分开陈述，不合并成「无新题」）**：
>   - ① **语料池差集**：`mianjing.json` 仍停在 **2026-11-19**（416 条 / 16 个 distinct post id），**全部已开采 → 差集恒为空**。⚠️ 题面字段是 **`q`** 不是 `question`（坑 99）。
>   - ② **镜像 / 站点通道**：34 仓刷新完成，**关键 L0 仓健康**——`specification` **2026-12-01**、`whatwg-html` / `wasm-spec` / `vite` / `vercel-ai` / `rspack` / `rolldown` / `universe` / `openai-agents-python` / `biome` / `nextjs` **2026-12-02**、`gpuweb` **2026-11-28**；**L2 题库仓仍无新增**（`interview-question` 停在 **2025-09-07**、`front-end-interview-handbook` 停在 **2026-10-05**）。`gap-audit.py` 判技术类面经已覆盖 **239/401**，两个主题空白（`延时消息 / 内存态持久化`、`同域并发连接数`）**均为已知误报**（坑 20 / 30）。
>   - ③ **站点搜索通道（本轮唯一有效通道）**：6 组关键词「AI Agent 面试 / Agent 开发 面经 / 大模型 Agent 一面 / RAG 检索 面试 / Agent 记忆 面试 / Agent 评测 面试」，6 页全部命中（270~278KB），**全局并集 75 个 distinct post id**，扣掉已开采 62 个后 **69 个从未开采**。⚠️ 坑 77 再验证：k5 与 k6 两组关键词返回的 **id 集合完全相同**（21 个）——**逐关键词计数会高估，必须全局去重**。
> - **本轮开采并录题的出处**：
>   - `nowcoder.com/feed/main/detail/e5abd2dc95934bf58177525b5736f290`（**科大讯飞 后端/agent开发 一面**，全文抓到 **15.5KB**）→ **开出「AI 代码审查的合并判定」一题**（原文「AI 生成的代码通过测试后，怎样判断是否可以合并？」「AI 生成点赞接口和全通过的测试，只有半小时评审，优先检查什么？」，并明确「**即使 AI 生成的代码和测试都通过，也要判断是否可以合并，尤其检查并发、幂等和一致性风险**」）。
>   - `llm-master` 的 `company/20260818alibaba_taotian_agent_interview.md`（**阿里淘天 Agent 面经，40KB，本轮最厚**）→ **L2 第二处出处**（原文「**模型生成工具调用，不等于工具已经执行；模型说改好了，也不等于磁盘真的变了**」「**新增一个类，不一定意味着调用链已经能选到它**」）。
>   - `llm-master` 的 `company/20261021meituan_agent_intern_interview.md`（**美团 Agent 实习**，26KB，FAQ 型）→ 提供「RAG 评测指标口径」这条线索的题面语境。
> - **本轮 L0 取证（全部现场核对官方原文，未凭记忆写）**：
>   - **WHATWG Streams 标准**（`streams.spec.whatwg.org`，1.9MB）：管道链中任一环接不住 chunk 即**沿链反向传播信号**，最终让源头「stop producing chunks so fast」——该过程即 **backpressure**；落地信号是 **`desiredSize`**（= `highWaterMark` 减去队列中所有 chunk 总大小）与 **queuing strategy**（字节流按字节计，普通流默认按 chunk 计，可用 `size()` 自定义权重）。**WHATWG HTML 的 SSE 规范**：`id` 字段供重连带 `Last-Event-ID` 续传、`retry:` 设重连间隔、**HTTP 204 No Content 是唯一能表达「停止重连」的码**；规范要求长连接用适当缓冲，**反向代理默认按块缓冲会破坏流式语义** → 服务端须发 `X-Accel-Buffering: no`。
>   - **Ragas 官方文档**（`docs.ragas.io` + GitHub raw 索引 md）：`Context Recall` = `|召回的相关上下文数| / |参考上下文总数|`（**纯集合运算**）；`Context Precision@K = Σ(Precision@k × v_k) / (top-K 中相关项总数)`，其中 `Precision@k = TP@k / (TP@k + FP@k)` 且 **TP/FP 为累积计数**；官方另有 `NonLLM*` / `IDBased*` 变体；`Faithfulness` 两步法（拆 claims → 与 context 交叉核对），**第二步可用 HHEM-2.1-Open 替代 LLM 判断**；`Faithfulness` 测「有无依据」**不保证结论为真**。
>   - **Claude Code 官方 Code Review 三份文档**：`code-review.md`（四阶段 Find → **Verify** → Rank → Post；**「review 本身既不批准也不阻塞 PR」**；**check run 结论是 `neutral`，GitHub 把 `neutral` 与 `skipped` 都计为 passing**；审查**只读 diff 与周边代码、不构建不运行**；**零发现 ≠ 代码无错误或不安全**）、`code-review-pull-requests.md`（**severity 三档 Important / Nit / Pre-existing**；severity counts 在 **Details 最后一行**的 HTML 注释 JSON 里，**只能取最后一行**）、`approvals-github-rules.md`（**要求「一个不是作者的人」批准**用 `seats: [{ count: 1, from: [humans, "!pr/authors"] }]`；**machine user 也算 person**，排除 AI 必须显式写 `"!acme-ci"`；**classifier 的答案可被 PR 正文引导**）。
> - **本轮题面里的代码示例全部实跑**（坑 81 / 103 / 107 / 115 / **118**）：三段示例用 Node 24 逐字运行。**其中第一版示例有真 bug 并被实跑拦下**：手写有界队列的示例最初把消费方写在了生产循环里（`for await` 内 `await` 消费方）→ **缓冲从未装满、`dropped` 恒为 0、示例证明不了任何事**；改成「生产不等待消费」的并发形态后才跑出 `produced=1000 / dropped=992 / 消费到的第一个是 token-993` 的正确形态。**检索指标示例的第一版把累积 precision 写成逐块计数** → `[X,A]` 与 `[A,X]` 都得 1.0，**排序信息被抹平**，按官方公式改成累积计数后才跑出 `[A,X]`=1.0 / `[X,A]`=0.5 / `[X,Y,A,B]`=0.4167。**severity 门禁示例**一次跑通（`BLOCKED` / `PASS_WITH_NITS` / `PASS` 三种判定）。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**AI 生成的代码测试通过后能否合并**」——**本轮已录为独立题**（见上）。
>   - 「**多 Agent 消息幂等：用什么 key 去重、怎么保证不重复回复又不漏回复**」（大疆 AI 全栈开发一面 #8）——与既有 `{#p0-agent-state-recovery-resume}` 的**幂等键 + 已发生副作用清单**同族，且既有 `{#p1-agent-async-status-consistency-levels}` 已覆盖「按幂等键重查」→ **不另立题**。
>   - 「**Router Agent 意图分类分错（该转人工的判成自动处理）如何发现与兜底**」（大疆一面 #2）——与既有 `{#p0-rag-intent-routing-multikb}` 的**路由错误代价 + 全局兜底索引**、以及 `{#p0-agent-hitl-guardrail}` 的 HITL 门禁同族 → **不另立题**。
>   - 「**5 个 Agent 串行协作 vs 单 Agent + 一堆工具**」「**端到端 P99 延迟**」（大疆一面 #1 / #9）——与既有 `{#p0-agent-vs-skill-boundary}`、`{#p1-agent-chain-latency-cost-optimization}` 覆盖 → **不录**。
>   - 「**本体化建模 vs CLI + Skill 两条路线**」（字节三面 / 科大讯飞 / 淘天三处一线问法）——**仍不录**：全库 `ontology` 0 命中、`本体` 仅 1 处无关命中，**缺 L0**（本体建模在公开语料里语义不统一，见缺口表既有条目），拿不到官方原文就只能自拟分层。
>   - 「**RAG 离线入库与在线问答如何拆开**」（字节 agent 开发一面 #15）——已被既有 `{#p0-rag-doc-parse-index-pipeline}` 的**五段入库流水线**覆盖 → **不录**。
>   - 「**Agent 主动推送消息（服务端主动发起，非一问一答）**」（小厂 agent 开发实习）——全库 `主动推送` 的 3 处命中全在 MCP subscriptions 语境，**缺 L0**（各家推送通道差异无统一官方口径）→ **不录**。
> - **本轮新发现、尚未开采的 post id（69 个，下一轮优先，别重复开采）**：`0192e08e2ef94b5fb1e1190daaf24b0f`、`0c1ce2157965452aa4298ed6e03b3197`、`0fabdc17ea3e43e881d516745c148327`、`2b58daeb9a3445c48e41ccbd7a30ee59`、`2dd9fc372c4c474e8a6b21671e424765`、`2f4e4cde4e524a16aae5f55a89c49273`、`2f9a0b6dc0d34384b6c7f1719b6ed462`、`353156414929575936`、`3a61d09fc2fb436f9bd5c1ed99b43330`、`3f358c64eb5a4daaab07071e14a91bf1`、`439125efe93b460baea2f71a5d454650`、`503208fb6931491eb375218317467a56`、`517c6443ff4b4d809d6ea9d038a66fc5`、`53542e2dcfd44b1d84b0ae55b4fc1b35`、`549b162c98c2492f8fabc044cfea326d`、`577bbe48f8f846159c5b4400c4f10204`、`69d8aa465048412e9d16d2765aecbcba`、`6f7d91703483461495da26c62d6a08ae`、`745d905b852a4e6a9a236e533fa62995`、`78da343a15a141ecb5ef518bbfcd3232`、`82ed705e2ca741f7b7b1e6e72d03a0b9`、`849905edce2a4af2a2b2e0a09d15af63`、`87ccbe8787ba4656ab3a61b2509e2b73`、`8d5aa7aa71b247ba9d5ee7205b43d3c1`、`916689521830289408`、`919630524673458176`、`921444774287003648`、`922460251717128192`、`925060040203972608`、`925738d51a77467d9f546aec46de588a`、`929428497989140480`、`940413460922249216`、`942167972557119488`、`947896667582259200`、`94b9da3ece204c8396942853fd5b9a33`、`952128712667901952`、`952586760465207296`、`954436847898263552`、`954791133714907136`、`955052079385477120`、`955832363534057472`、`956575951788244992`、`957044364578979840`、`957306237417160704`、`957592878191054848`、`957636990214705152`、`957646394792120320`、`957692348706664448`、`957765476208185344`、`957807904994701312`、`969f6111a30e477ca30e1823b1a399e7`、`96b5c8bd74e842309e991654c9a9b2de`、`a49818dd5bed4747b8eca12584706502`、`ac8e7fd8302549cbb8a959b8b914128f`、`b35b738e72b544afa0ab6053aeac4a70`、`b9920496f95f42b7ab379beac40afb47`、`c325a58591c44b42919f2a4984ed12b8`、`c56bdea52ff44950912009915e758a07`、`c837307a81854e208eea037766f0bdcf`、`d4d71b2d04844652b1ed6bf27d8d5060`、`d944d7a4276c435abbc42400c2bbe69c`、`df02224cacb44c8ab0a5e86655eff72b`、`e2d7d87cab1c41c6a70d9eef166ec1c1`、`e4351ac7f6c54337befa9ed94e833c14`、`e5abd2dc95934bf58177525b5736f290`、`eac0a721669a442498f8bdbed67a8f0a`、`f4ce1e920f1b48eea1bfa5dac32cfafc`、`facaecedc70e4fffbc4e556ba7b7998d`
> - ⚠️ **本轮修正了抽取器**：搜索页预览抽取改用坑 76 的可靠顺序（先按 `href="/feed/main/detail/<id>"` 或 `/discuss/<id>` 抓 id，再就近取标题，再按 `id="feed-(dynamic|post)-content-<id>"` 块内的 `class="placeholder-text"` 取预览），并**全局去重后再算差集**（坑 77）。
> - **下一轮选题建议**：①**牛客搜索页继续换关键词**（本轮有效的是「AI Agent 面试 / RAG 检索 面试 / Agent 评测 面试」，**务必全局去重**）；②**`llm-master` `company/` 子目录剩余文件**（本轮已下载 6 个并精读 6 个，**尚余 4 个未精读**——`20261010lixiang_intelligent_application_interview.md` 27KB / `20261015meituan_agent_campus_interview.md` 23KB / `20261012xiaohongshu_ai_engineer_interview.md` 19KB / `20260919bytedance_fanqie_agent_intern_interview.md` 16KB / `20260506bytedance.md` 32KB，**本轮已全部下载**）；③**镜像仓新提交**。

> **2026-12-04 开采记录（牛客搜索页第十一轮 + `llm-master` `company/` 子目录首次精读 + arXiv OPSD 论文簇取证 + Claude Code 官方文档取证）**：本轮出题 **3 道**——**蒸馏的教师/学生上下文错配与 OPSD**、**无人值守下的自动验收（错误放行率 vs 自动处理覆盖率）**、**改动效果的因果归因（双臂对照 + Δ + 消融）**。
> - **三条通道的状态（按坑 64 分开陈述）**：
>   - ① **语料池差集**：`mianjing.json` 仍停在 **2026-11-19**（416 条 / 16 个 distinct post id），**全部已开采 → 差集恒为空**；**该池已停更，不得把「差集为空」写成「无新题」**。
>   - ② **镜像 / 站点通道**：34 仓刷新完成，**关键 L0 仓健康**——`specification` / `whatwg-html` / `wasm-spec` / `vite` / `vercel-ai` / `rspack` / `rolldown` / `universe` / `openai-agents-python` / `biome` / `nextjs` 均 **2026-12-03**，`proposals` **2026-12-02**、`gpuweb` **2026-11-28**；**L2 题库仓仍无新增**（`interview-question` 停在 **2025-09-07**、`front-end-interview-handbook` 停在 **2026-10-05**）。**Agent Interview Hub 主站 `index.html` 为 1,356,052 字节，与上轮记录完全一致 → 内容未变**（坑 64 的正面确认）。
>   - ③ **站点搜索通道（本轮唯一有效通道）**：6 组关键词「AI Agent 面试 / Agent 开发 一面 / 大模型 Agent 评测 / RAG 检索 面试 / MCP 协议 面试 / Agent 记忆 面试」，**3 组成功（270~277KB）、3 组频控骨架（6KB，坑 67）**；成功页共 **56 个 distinct post id，扣掉已开采的 4 个后有 52 个未开采**。
> - **本轮开采并录题的出处**：
>   - 牛客 `c46b16d3177a446fa0b04e19dfc2eb6c`（**腾讯大模型算法岗一二面面经**，feed 形态）→ **开出「蒸馏的教师/学生上下文错配与 OPSD」一题**。
>   - `llm-master` 的 `company/20261015meituan_agent_campus_interview.md`（**美团 AI-Agent 开发秋招一面，14 问，FAQ 型 3 问 + 正文 14 问**）→ **开出「无人值守下的自动验收」与「改动效果的因果归因」两题**。⚠️ **该文件的 14 问清单在正文里、FAQ 只有 3 问**——**只抽 frontmatter 会漏掉 11 问**（坑 105 的补充：`faq:` 不是该文件的完整题面）。
>   - 牛客 `952644146785734656`（**小红书 Agent 研发 凉**，discuss 形态）→ 录题第二处出处（「Agent 离线评测和在线评测有什么区别？为什么离线分数很高，上线后还是不好用？」）。
>   - 牛客 `955052079385477120`（**字节抖音电商 AI Agent 开发一面**，discuss 形态）→ 「三级 Agent 是否必要，编排层为什么也要用 Agent？」（**去掉中间层再比成功率、耗时与成本** = 消融）。
>   - 牛客 `942861143775666176`（**美团 AI-Agent 一面 70 分钟只问「怎么证明它行」**，discuss 形态）→ 「评测集从哪来，比模型选哪个更致命」。
> - **本轮 L0 取证（全部现场核对原文，未凭记忆写）**：
>   - **arXiv OPSD 论文簇**（**每个 id 都核了 `citation_title`**）：2605.18141（OPSD 综述）/ 2606.11559（HINT）/ 2607.10805（Thinking Collapse）/ 2609.38360（SCOUT）/ 2611.19273（B-OPSD）/ 2602.12275（OPCD）/ 2608.06296（U-OPSD）。**这条通道是 2026 年的全新论文簇**——检索时用 `abs:"context distillation"` 与 `abs:"OPSD"` 两条 arXiv API 查询各命中一批，**用标题反查比凭记忆拼 id 稳**（坑 56 / 69）。
>   - **Claude Code 官方 `plugins/plugin-evals.md`**：双臂对照（with / without）、**Δ = with 减 without**、**每用例默认跑三次取均值**、**只在 with-arm 才可能通过的 grader 必须在两臂都排除打分（否则虚增 Δ）**、**Δ 不改变退出码**、CI 须 pin `--model` 与 `--judge-model`、`partial: true` 与被跳过付费 grader 的运行不得进趋势图。
>   - **Claude Code 官方 `memory.md`**：「规则文件与自动记忆**只是上下文，不是强制配置**，要拦动作须用 **PreToolUse hook**」；自动记忆的写入准入（只写 `user` / `feedback` / `project` / `reference` 四类、跳过能从代码推导的内容、索引最多加载前 200 行或 25KB）。
>   - **Claude Code 官方 `approvals-setup.md`**：**observe mode**（只观察、check 通常计为 passing、不阻断）→ enforce 的渐进放量节奏。
> - **本轮题面里的代码示例全部实跑**（坑 103 / 107 / 115 / 118）：三段示例用 Node 24 `--experimental-strip-types` 逐字运行并断言。**第一版断言自己写错了一处算术**（把 10/15 写成 0.6，实际 0.667）——**被断言拦下后改正的是测试、不是实现**，再次证明「示例必须实跑」拦的是**两边都可能错的**。
> - **本轮修正的两个抽取错位（新坑 120 / 121）**：① 牛客搜索页的**标题在 DOM 里位于内容容器之前**，按容器往后找标题会把每个标题安到下一条帖子上（**预览归属对、标题归属错**，两者必须分开验证）；② 探活帖 URL 时**边缘缓存会把上一个请求的页面返回给你**，导致有效链接被判无效。**本轮已据此改正了 Q3 延伸阅读里三条 nowcoder 链接的公司名与 URL 形态**（原来把「字节抖音电商」当成「启云方」、「小红书」当成「美团」）。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**隐式负反馈信号**（重新生成 / 大段改写 / 中途关页 / 转人工 → TraceID）」——**缺 L0**，且与既有 `{#p0-eval-badcase-feedback-loop}` 的采集源同域。
>   - 「**记忆写入的准入与错误写入的回滚**」——与既有 `{#p1-agent-memory-persistence-layers}` 同域且已被完整论证（坑 74：另一个层 → 作追问扩展）。
>   - 「**工具选错的分层归因与返回态语义**」（美团校招第 13 问）——与既有 `{#p1-tool-selection-funnel-metrics}` 同域。
>   - 「**无人工审核下的可靠性**」本轮**已录**，但「**错误放行率 / 覆盖率的联合门禁在 CI 里怎么配**」尚无官方口径，下轮可补。
> - **下一轮选题建议**：①**牛客搜索页继续换关键词**（本轮有效的是「AI Agent 面试 / 大模型 Agent 评测 / RAG 检索 面试」，**务必全局去重**）；②**`llm-master` `company/` 子目录本轮已全部下载**，下一轮按 `size` 降序精读剩余的 `20261010lixiang` / `20261015meituan_agent_campus`（已精读）/ `20261012xiaohongshu` / `20260919bytedance_fanqie`；③**arXiv 的 OPSD / 上下文蒸馏论文簇还有余量**（`2609.38360` 的 SCOUT 只查到一篇，可继续按 `abs:"on-policy distillation"` 扩展）；④镜像仓新提交。精读**：`company/20260506bytedance.md` 32KB、`company/20260919bytedance_fanqie_agent_intern_interview.md` 16KB、`company/20260928kuaishou_agent_interview.md` 21KB、`company/20261010lixiang_intelligent_application_interview.md` 27KB、`company/20261012xiaohongshu_ai_engineer_interview.md` 19KB、`company/20261020baidu_agent_interview.md` 21KB）；③**补 L0**：本体化建模的官方口径、Agent 主动推送的通道标准。

> **2026-12-06 开采记录（牛客搜索页第十二轮 + `llm-master` `company/` 与顶层全部精读 + arXiv / scikit-learn / SRE Workbook / PIPL 一手取证）**：本轮出题 **3 道**——**模型自报 confidence 的概率校准**、**个人信息删除的跨层清点与处置分档**、**Agent 灰度发布（回放 / 影子流量 / 金丝雀分析）**。
> - **三条通道的状态（按坑 64 分开陈述，不合并成「无新题」）**：
>   - ① **语料池差集**：`mianjing.json` 仍停在 **2026-11-19**（416 条 / 16 个 distinct post id），**全部已开采 → 差集恒为空**。⚠️ 题面字段是 **`q`** 不是 `question`（坑 99）。**该池已停更，不得把「差集为空」写成「无新题」**。
>   - ② **镜像 / 站点通道**：34 仓刷新完成（update 阶段跑满看门狗、多个仓触发 `CLONE_TIMEOUT`，但**镜像健康度只看各仓最后提交时间**：坑 91 的判据）。关键 L0 仓：**`whatwg-html` 2026-12-05**、`vercel-ai` 2026-12-04、`specification` / `vite` 2026-12-03；**L2 题库仓仍无新增**（`interview-question` 停在 **2025-09-07**、`front-end-interview-handbook` 停在 **2026-10-05**）。`gap-audit.py` 判技术类面经已覆盖 **241/401**，两个主题空白（`延时消息 / 内存态持久化`、`同域并发连接数`）**均为已知误报**（坑 20 / 30）。
>   - ③ **站点搜索通道（本轮唯一有效通道）**：8 组关键词（`Agent 沙箱 隔离` / `Agent 可观测性 追踪` / `大模型 应用 部署 推理` / `Agent 编排 工作流` / `AI Agent 落地 业务` / `Agent 评测 回归` / `大模型 推理 服务` / `Agent 知识库 切片`），**4 组成功（140~288KB）、4 组频控骨架（6KB）**；全局并集 **61 个 distinct post id**，扣掉已开采 14 个后 **47 个从未开采**。⚠️ **坑 77 / 124 再验证**：成功页之间 id 大量重叠，**必须全局去重后再报数**；**SEO 垃圾占比很高**（平安银行年终奖等 10 条），**必须逐条看标题过滤**，只数 id 会高估有效候选。
> - **本轮开采并录题的出处**：
>   - 牛客 `928759802400870400`（**携程 Agent 开发秋招一面**）→ **开出「概率校准」一题**（原文「**不能直接把模型生成的 confidence 当成真实概率，最好使用标注数据做校准，例如温度缩放、保序回归或基于错误率的阈值学习**」）。同帖另提供灰度题的一线出处（「**上线前可以采用影子流量或回放测试**；模型、Prompt、知识库和工具版本发生变化时，自动执行回归集」）。
>   - 牛客 `927643502077317120`（**中国平安 Agent 应用开发（实习）一面**）→ **开出「个人信息删除」一题**（原文「**当用户要求删除数据时，应能定位原始文档、切片、向量、缓存和评测副本。对于已经训练进模型的数据，还需要评估是否使用可追溯数据集和后续增量修复方案**」）。同帖另提供「知识库政策版本与生效时间」「工具幂等 ID」「多语言文档入库」等线索。
>   - 牛客 `953777276263333888`（**vivo Agent 开发工程师二面**）→ 灰度题的第二处 L2（「**小规模回归能给出是否恢复受限试用的依据，真实完成率还要靠后续试用数据**」）；同帖另提供「逐条比对工具调用序列 vs 检查环境最终状态」线索。
>   - 牛客 `912836825348116480`（**智象未来 Agent 开发一面**）→ 「知识更新涉及原始文档、切片、向量索引、关键词索引和查询缓存，不能只更新其中一层」的线索；**本轮未录**（与既有 `{#p1-vector-index-version-switch-tombstone}` 同域）。
>   - 牛客 `939320660424130560`（**小红书 AI Agent 开发岗面经-02**）→ 「Chunk 切片粒度太大 / 太小分别会造成什么问题」「非 Markdown 源（PDF / PPT / 图片 / 网页）如何进 RAG」两条线索；**本轮未录**（切片与文档解析均已被既有 `{#p0-rag-doc-parse-index-pipeline}` 与 `{#p1-rag-parent-child-index}` 覆盖）。
> - **本轮 L0 取证（全部现场核对原文，未凭记忆写）**：
>   - **Guo et al. 2017「On Calibration of Modern Neural Networks」**（arXiv:**1706.04599**，**citation_date = 2017/06/14**，citation_title 与作者 Guo / Pleiss / Sun 逐项核对）：原文 *"modern neural networks, unlike those from a decade ago, are poorly calibrated"*；**temperature scaling 是 Platt Scaling 的单参数变体**；深度 / 宽度 / weight decay / BatchNorm 均影响校准。
>   - **scikit-learn 官方 `Probability calibration`**（`scikit-learn.org/stable/modules/calibration.html`，200 / 72KB）：三种后处理 = **sigmoid（Platt，保序）/ isotonic（保序回归，官方明写**会引入预测概率的并列 ties**，**要看排序 / AUC 就改用 sigmoid**）/ temperature（`softmax(z / T)`，仅多分类提供）**。
>   - **GDPR Article 17**（`gdpr-info.eu/art-17-gdpr/`，200 / 89KB；**eur-lex 的 CELEX 与 eli 两个入口本机均返回 0 字节**，见坑 127）：right to erasure = 权利 + 法定事由 + 例外。
>   - **《个人信息保护法》第四十七条**（**全国人大官网** `www.npc.gov.cn/npc/c2/c30834/202108/t20210820_313088.html`，200 / 42KB）：「**主动删除**」五类事由 + 第二款「**法律、行政法规规定的保存期限未届满，或者删除个人信息从技术上难以实现的，个人信息处理者应当停止除存储和采取必要的安全保护措施之外的处理**」——**这句是「权重删不掉」的合法落点**。
>   - **机器遗忘 SISA**（arXiv:**1912.03817**，**citation_date = 2019/12/09**，Bourtoule et al.）：训练数据切成互不相交的分片、各分片独立训练，使遗忘一个点的影响被限制在单个分片模型内；综述 arXiv:**2209.02299**（**2022/09/06**，`citation_title` 核对为 "A Survey of Machine Unlearning"）。⚠️ **坑 69 / 96 再验证**：凭记忆写的 `2309.07241` **实为一篇射电天文论文**（"PG1004+130: Hybrid Morphology Source or a Restarted FRII?"），**靠 `citation_title` 拦下**，再用 `ti:"Machine Unlearning"` 的 arXiv API 反查才拿到正确 id。
>   - **Google SRE Workbook《Canarying Releases》**（`sre.google/workbook/canarying-releases/`，200 / 80KB）：金丝雀信号**必须与对照信号可比**；指标**必须可归因**；核心问题是「**新版本彻底坏了，多久能发现并回滚**」。⚠️ **坑 126**：`/sre-book/canarying-releases/` 是 **404**，而 `/sre-book/monitoring-distributed-systems/` 虽 200 / 73KB 但正文 `canary` **0 命中**（只是目录页）。
>   - **Argo Rollouts 官方文档**（`/features/specification/` 200 / 118KB、`/features/analysis/` 200 / 234KB）：金丝雀三要素 = `setWeight`（流量比例）/ `pause`（暂停）/ `rollbackWindow`（保留历史版本用于快速回切），配 `Analysis` 模板用指标自动判定继续放量还是中止回滚。
> - **本轮题面里的代码示例全部实跑**（坑 81 / 103 / 107 / 115 / 118 / **128**）：三段示例用 Node 24 `--experimental-strip-types` 逐字运行并断言。**第一版夹具失真并被实跑拦下**：温度缩放示例最初用「高分段实际正确率 60%」的手工夹具，**拟合出的最优 T 顶在网格上界 6.0**、ECE 只从 0.4849 降到 0.2568，**看起来像温度缩放修不好过度自信**；改成「把真实 logit **乘 2.5 倍**」的构造后，最优 **T = 2.55 精确复原放大系数**、**ECE 0.1554 → 0.0139**、**排序不变 = true**、阈值 0.9 下**误放行 31 → 1 但漏放行 158 → 275**（**权衡必须一起报**，见坑 128）。另两段示例一次跑通：删除清点（11 层 → `mustRemove = 9`、`stopped = ['模型权重']`、`unhandled = []`）、金丝雀门禁（正常 promote / 完成率塌陷 rollback / 成本暴涨 rollback / 延迟劣化 rollback / **样本量不足 hold**）。
> - **本轮判定为「有价值但未录」的候选**：
>   - 「**分布式锁租约过期后旧执行者仍会写入错误结果**」（VIVO 一面）——**不录**：既有 `{#p0-multi-agent-conflict-resolution}` 的核心结论**已写明「租约过期会脑裂」**，且表格把它列为悲观锁的失败模式（**坑 129：关键词 0 命中也只是线索**）。
>   - 「**多租户下防止检索缓存与语义缓存造成数据泄漏**」（VIVO 一面）——**不录**：既有 `{#p1-semantic-cache-similarity-threshold-false-hit}` 的追问已覆盖「**缓存键必须包含用户特征**」，且 `{#p1-rag-permission-aware-retrieval-access-control}` 覆盖读路径隔离。
>   - 「**评测时逐条比对标准工具调用序列 vs 检查环境最终状态，各会漏掉什么**」（VIVO 二面）——**不另立题**：与既有 `{#p0-agent-process-metrics-prm}` 的「预期工具调用序列与实际轨迹做步骤级对齐」**同域的更锐一层**（坑 74），建议作该题追问扩展。
>   - 「**知识库不能只保存一份最新文本，每个文档要有版本号 / 生效时间 / 失效时间 / 适用国家 / 业务渠道**」（平安）——**本轮不录**：与既有 `{#p1-vector-index-version-switch-tombstone}`（版本号 + 活动版本 + 墓碑）**同域**，且 bitemporal 取证入口弱；**留作该题追问扩展**。
>   - 「**Agent 状态为什么不能只保存 messages**」「**多 Agent 为什么常比单 Agent 效果更差**」「**记忆的更新与过期**」——分别与 `{#p0-agent-state-recovery-resume}`、`{#p0-agent-autonomy-vs-workflow-orchestration}`、`{#p1-agent-memory-persistence-layers}` 同族 → **不录**。
>   - 「**老系统没有接口概念也没有接口文档，怎么自动生成回归脚本**」（字节数据中台）——**缺 L0**，且属测试工程通用问题 → **不录**。
> - **本轮新发现、尚未开采的 post id（42 个，下一轮优先，别重复开采）**：`7be69cbb954249ac90f6ad3a58d93e7c`、`5a81076246834346a1012fcaaae93435`、`695312843297529856`、`671393985969016832`、`353158436160479232`、`353158316853501952`、`353156527219482624`、`67af7e4cd38941d9b0c6b2b81ed1fc32`、`353156011190067200`、`353158662904553472`、`8f52deb964744769a9f9411a433e6ebf`、`931476137576845312`、`0b91e9f5fbba4af4865c6fadc9a790e8`、`930572525178748928`、`933726395715317760`、`929137837901873152`、`958040388311224320`、`939104744570736640`、`926970314494349312`、`949385383874195456`、`921523023482458112`、`2eff01998ecd46479e1541c8104bfe0e`、`914102390276513792`、`73cdb979db9947788f276d9e2ced297e`、`941960268295294976`、`932945632514277376`、`956601564423036928`、`930796688640397312`、`929182786928279552`、`958683604312166400`、`932565368587976704`、`928330146736537600`、`698fca814c1a486d951a4dd447087f30`、`920372737799979008`、`b6b453976c2d4e43a872054d695c2fe2`、`919952161901936640`、`b0877a3e3c8c4587b7e1eacb76eb9fbf`、`291ba3fdde0d498cb84e9e89e23d3160`、`922659486983036928`、`97ce39f0091f4d92b86093a6eb367aef`、`602236dedc8a4d148ea393f4bf540272`、`864821937527128064`。
>   - ⚠️ 其中 `35315xxxxxx` 一族是**平安银行校招面经**，与 AI 无关，**不必开采**。
> - **`llm-master` 通道本轮已彻底精读**：`docs/interview/llm/` **顶层 29 个文件 + `company/` 子目录 10 个文件全部下载并按题型抽取**（FAQ 型一条正则抽 3~5 条、正文型按引号块与「面试官问：」行抽），合计 **70 条候选**，**逐条做覆盖判定后全部与既有题同族或同域**——**这条通道本轮无新考点**，下一轮不必再整体重扫，改为**只看新增文件**。
> - **下一轮选题建议**：①**牛客搜索页继续换关键词**（本轮有效的仍是 `大模型 应用 部署 推理` / `Agent 编排 工作流` / `Agent 评测 回归` / `Agent 知识库 切片`，**务必全局去重 + 逐条看标题过滤 SEO**）；②**补 L0**：知识库 bitemporal（生效 / 失效时间与适用范围的检索口径）、多模态 RAG 检索侧的跨模态同库干扰、vLLM chunked prefill（**三条均为跨轮遗留缺口**）；③**镜像仓新提交**；④**本轮留存的 42 个 post id 中优先核** `931476137576845312`（百度 Agent 后端三面：Workflow / Skill 与自愈）、`0b91e9f5fbba4af4865c6fadc9a790e8`（字节 Agent 研发一面：编排范式、Multi-Agent vs Sub-Agent、长期记忆的存取加载）、`698fca814c1a486d951a4dd447087f30`（字节数据中台：无接口文档的老系统怎么自动生成回归）、`949385383874195456`（阿里 AI Agent 二面：确定性工作流与自主 Agent 的选型边界）。
