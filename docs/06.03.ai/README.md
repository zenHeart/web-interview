# AI 智能工程 (AI Engineering) 体系导读✅

> **系统面试证据合同**：[agent-interview-eval-v1 说明与样例](./agent-interview-eval-v1.md) · [schema](./agent-interview-eval-v1.schema.json) · [校验器](../../scripts/validate-agent-interview-eval.mjs)


在大模型（LLM）与智能体（Agent）深度重塑软件工业的 2026 年，**AI 智能工程已成为现代高级前端架构师与全栈技术专家的核心分水岭**。根据头部大厂与高薪技术岗位（35K~160K+）的真实画像，现代工程师已全面跳出“简单的 Chat 对话框接入”这一原始阶段，深度进入**“交互体验重构（流式/Generative UI）、Agent 运行载体（Harness/MCP/Skills/Subagents）、端侧异构推理（WebGPU/本地 RAG）以及效能规范守卫（Spec-Driven/质量门禁）”**四大核心战役。

本项目严格遵循**布鲁姆修订版认知分类学（Bloom's Taxonomy）与“技术问题域高内聚 × 认知深度递进”的双轴信息架构（IA）**，为前端与全栈工程师构建了一套自底向上、由浅入深的专业知识与能力测评体系。

---

## 知识架构与认知演进全景图 (Dual-Axis Architecture)

```mermaid
graph TB
    subgraph Tier0["Tier 0: 概念基石与底层假设 (00.concept.md)"]
        T0_1["Token 的物理本质与 BPE 算法原理"]
        T0_2["自回归 Next-Token 机制 vs 确定性 UI 状态机"]
        T0_3["Prompt Engineering 体系与采样参数 (Temperature/Top-P)"]
        T0_4["Token 计量与长上下文动态预算管理 (Context Budget)"]
        T0_5["上下文工程 (Context Engineering)：注意力预算、最小高信噪比集合与三条对策"]
    end

    subgraph Tier1["Tier 1: 大模型原理与前端认知 (01.llm-basics.md)"]
        T1_1["前端视角的 Transformer: Self-Attention 与多头注意力机制"]
        T1_2["大模型幻觉根因 (Hallucination) 与前端工程防范降低机制"]
        T1_3["结构化输出与模式契约 (Structured Outputs / JSON Schema / Zod)"]
        T1_4["Embedding 向量嵌入原理、高维向量空间与余弦相似度"]
        T1_5["微调 / RAG / Prompt 三条路线的选型边界与成本结构"]
        T1_6["位置编码机制 (RoPE / ALiBi) 与长上下文外推原理"]
        T1_7["复读机退化重复生成的成因诊断与分层干预"]
        T1_8["LoRA 与 QLoRA：参数高效微调的显存账本与量化前提"]
        T1_9["ChatGPT 的强化学习：SFT / 奖励模型 / PPO 三段式对齐"]
        T1_10["MHA / MQA / GQA 三种注意力变体与 KV Cache 体积账"]
        T1_11["混合专家模型 (MoE)：稀疏专家路由与负载均衡"]
        T1_12["Scaling Law 与算力最优的模型-数据配比"]
        T1_13["Transformer 三种架构范式 (Encoder/Decoder/Enc-Dec) 与任务选型"]
        T1_14["模型涌现能力 (Emergent) 与度量方式造成的假象"]
        T1_15["微调中的灾难性遗忘：EWC / LwF / 重放与 LoRA 缓解"]
        T1_16["SFT 数据集工程：质量优先于数量与构建流水线"]
        T1_17["Pre-norm + RMSNorm：现代大模型的稳定性配方"]
        T1_18["SSM / Mamba 与 Transformer 的取舍：线性复杂度换来的能力代价"]
        T1_19["GRPO：PPO 的 critic 成本账与组内相对优势基线"]
        T1_20["LLaMA 1/2/3 代际演进：尺寸、上下文与训练数据量基线"]
        T1_21["Chain-of-Thought 分步推理与规模门槛：Self-Consistency 的补位"]
        T1_22["多模态对齐 (VLM)：CLIP 对比学习与 LLaVA 视觉指令微调的两阶段"]
        T1_23["幻觉检测与度量：事实性 vs 忠实性、原子事实判定与度量选型"]
        T1_24["蒸馏的教师/学生上下文错配：特权信息、思考塌缩与 OPSD 修正"]
        T1_25["私有化部署 vs 公有 API 的选型账：固定成本、盈亏平衡利用率与来源抽象"]
    end

    subgraph Tier2["Tier 2: 流式交互与生成式 UI (02.ui-interaction.md)"]
        T2_1["流式响应通信链路 (Fetch ReadableStream / SSE / TextDecoder)"]
        T2_2["Markdown AST 容错增量排版与代码块/公式防抖"]
        T2_3["生成式 UI (Generative UI) 动态组件与 Shadow DOM 沙箱"]
        T2_4["多轮复杂分支会话树状态机 (Branch Tree / 时光旅行 / 撤销重试)"]
        T2_5["流式并发打断：排队、打断与最终渲染顺序保证"]
        T2_6["流式 ASR 的临时结果与最终结果：稳定前缀渲染"]
        T2_7["流式背压与流控：SSE 无背压通道、有界缓冲与语义边界切分"]
        T2_8["文本与结构化内容混流的定序契约：槽位 index、原子渲染与续传游标"]
        T2_9["流式终态三态：完成 / 未完成 / 失败与投机补齐的撤回"]
        T2_10["SSE 断线重连的恢复与去重：可回放日志、高水位衔接与三层幂等"]
    end

    subgraph Tier3["Tier 3: 智能体工程与前端载体 (03.agent-engineering.md)"]
        T3_1["Agent 核心四要素 (LLM 大脑 / 规划 Planning / 记忆 Memory / 工具 Tools)"]
        T3_2["主流 Agent 产品与框架对比 (Cursor / Claude Code / AutoGen / LangGraph / CrewAI)"]
        T3_3["Agent 扩展手段体系 (Function Calling / MCP / Skills / Subagents)"]
        T3_4["智能体宿主 (Agent Harness) 状态机与思考链流式可视化"]
        T3_5["高风险工具 Human-in-the-Loop (HITL) 动态授权拦截门禁"]
        T3_6["DAG 工作流编排画布 (AI Workflow Canvas / 拓扑排序 / 流式执行)"]
        T3_7["Agent = Model + Harness：Harness 决定能力上限"]
        T3_8["专职 Agent vs Skill 的抽象边界与上下文成本"]
        T3_9["自主决策 vs 固定 Workflow 编排的切换信号"]
        T3_10["多 Agent 并发协作的调度冲突 / 输出冲突 / 失败传播"]
        T3_11["辩论式多 Agent 互相挑错的信息不对称设计"]
        T3_12["千级并发 Agent 沙箱的隔离选型与资源池调度"]
        T3_13["长任务超时预算分层与用户中断的可续跑语义"]
        T3_14["Agent 多次执行的稳定性度量与轨迹分叉定位"]
        T3_15["Agent / Orchestrator / Harness / Runtime 四层职责边界"]
        T3_16["Agent 多步工具轨迹的 Reward 设计与信用分配"]
        T3_17["审批快照与执行绑定：TOCTOU 缝隙与幂等兜底"]
        T3_18["Agent 失败归因分解：模型能力 / 上下文 / 任务粒度 / 工具可靠性"]
        T3_19["Agent 链路端到端延迟与成本优化：分解、并行、缓存、降级"]
        T3_20["提示注入防御：直接注入与间接注入的纵深架构"]
        T3_21["Reflexion 语言化强化：反思记忆与失败经验复用"]
        T3_22["ReAct 交错 vs Plan-and-Execute 解耦：规划与执行的耦合时机"]
        T3_23["多 Agent 拓扑选型：中心协调者 vs 自组织 swarm 与拆分粒度"]
        T3_24["跨 Agent 交接消息契约：目标 / 约束 / 证据 / 进度与授权不可转授"]
        T3_25["Skill 粒度划分与换基座模型后的触发评测回归"]
        T3_26["工具调用链路的凭据隔离与授权边界：凭据不进上下文、受众绑定与禁止透传"]
        T3_27["Agent 改文件的并发一致性：Edit 的 CAS 语义与 worktree 隔离"]
        T3_28["Agent 自进化的数据供给与质量闭环：数据来源、可验证性判据与产物准入门禁"]
        T3_29["生产轨迹到训练数据集：失败分层与同任务内偏好对构造"]
        T3_30["专用工具的权限 / 输出 / 错误三重契约 vs 万能 Shell"]
        T3_31["Planner 工具可见性：能力目录注入与计划可执行性预检"]
        T3_32["长任务状态的一致性等级：前端投影、版本护栏与分级兜底"]
        T3_33["工具权限规则求值：deny / ask / allow 优先级与六种权限模式"]
        T3_34["Graph Engineering 控制图：节点 / 边 / 状态与 Loop 的关系"]
        T3_35["Skill 冲突裁决与版本治理：优先级 / 作用域 / 基线回归"]
        T3_36["Agent 安全评测集：攻击面枚举、硬门禁与发布判据"]
        T3_37["审核与生成的同源盲点：错误相关性、探针集与异源判据"]
        T3_38["合规红线的确定性拦截：规则层兜底线、模型层判语义"]
        T3_39["多 Agent 委派深度上限与环检测：防乒乓与原样退回禁令"]
        T3_40["个人信息删除的跨层清点与处置分档：派生副本、停止处理与删除回执"]
        T3_41["Agent Loop 终止判据：tool_calls 与最终回答标记的信号冲突与优先级"]
        T3_42["脱敏与可排查性：分级脱敏、原始值哈希取证与只追加审计哈希链"]
        T3_43["沙箱抽象层：容器不是沙箱、Manifest/Session/Snapshot 三层契约与 backend 决定的隔离"]
        T3_44["受控编辑：改权重 vs 改记忆的选型判据与编辑成功/局部性/泛化性三指标"]
        T3_45["Plan Mode 运行时契约：规划态只读收缩、shell 三档审批与计划工件交接"]
        T3_46["Computer Use 动作闭环：观察-动作-执行-验证、坐标换算与结构化接口选型"]
        T3_47["Agent 身份与用户身份分离：委派语义、冒充边界与审计三元组"]
    end

    subgraph Tier4["Tier 4: 协议生态与质量工程 (04.protocols-ecosystem.md)"]
        T4_1["Model Context Protocol (MCP) 客户端规范与工具发现"]
        T4_2["团队级 AI 编程工具链落地与代码审查安全质量门 (Quality Gate)"]
        T4_3["Spec-Driven Development (SDD) 规约驱动工程体系"]
        T4_4["大模型应用自动化评测 (Eval Benchmark) 与回归防护"]
        T4_5["线上 bad case 回流评测集与切片式退化发现"]
        T4_6["LLM-as-a-Judge 乐观偏差与人工锚点校准"]
        T4_7["大小模型混合路由：校验升级、兜底与限流"]
        T4_8["工具定义的渐进式发现：Catalog-Inspect-Execute 三层与缓存约束"]
        T4_9["评测指标选型：BLEU/ROUGE 失效边界与 NDCG 排序场景"]
        T4_10["Agent 过程级评测指标与 PRM 步骤级监督"]
        T4_11["A2A (Agent2Agent) 协议：Agent 间通信与同 MCP 的分工"]
        T4_12["Skill 路由准确率评测：触发率与误触发门禁"]
        T4_13["ASR WER 与下游任务指标的错位与分层诊断"]
        T4_14["公开基准选型：GAIA / SWE-bench / AgentBench / WebArena 的维度边界"]
        T4_15["AI 应用可观测性：Tracing / Metrics / Logs 与 OpenTelemetry GenAI 语义约定"]
        T4_16["生成模型评测：FID / CLIP Score / 人类偏好与「准 vs 全」的分离"]
        T4_17["并行工具调用的执行语义：协议层并行 vs 执行层并行与结果回填契约"]
        T4_18["工具入参的确定性校验与语义歧义补全：可恢复纠错的回填契约"]
        T4_19["既有接口工具化的 MCP 契约：入参语义化、出参可校验与错误可自纠"]
        T4_20["Streamable HTTP 响应模式选型：单 JSON 与 SSE 流的代价与取消语义"]
        T4_21["MCP tasks 扩展：长耗时工具的异步执行、轮询回填与协作式取消"]
        T4_22["自建评测集构造：维度标签、dev / holdout 切分与近重复泄漏检测"]
        T4_23["MCP 有状态工具的显式句柄：协议无 session 下的跨调用状态"]
        T4_24["MCP 工具契约演进与兼容：逐请求版本协商与改名 / 语义变更"]
        T4_25["Code Review Agent 的指标可信度：分母口径、Cohen's Kappa 与基率悖论"]
        T4_26["工具选择漏斗分层度量：召回 / 选型 / 参数 / 任务四层归因"]
        T4_27["代码 Agent 补丁的 base commit 锚定与三方合并：漂移下的落地与门禁"]
        T4_28["RAG 检索侧指标口径：Context Precision 与 Context Recall 的覆盖与排序"]
        T4_29["AI 代码审查的合并判定：severity 分级、check run 结论与人工门禁不可替代"]
        T4_30["无人值守自动验收：错误放行率与自动处理覆盖率的联合门禁"]
        T4_31["改动效果的因果归因：双臂对照、Δ 与消融"]
        T4_32["概率校准：confidence 与实际频率的偏差、温度缩放与拒答阈值"]
        T4_33["Agent 灰度发布：回放、影子流量与金丝雀分析的分层判据"]
        T4_34["MCP 工具危险度缺失：合法权限的数量维度与五道服务端闸门"]
        T4_35["工具注册中心元数据契约：三层字段、按请求裁剪与版本灰度"]
        T4_36["多厂商模型接口互操作：Open Responses 的 items、语义化流式事件与能力矩阵"]
        T4_37["运行内工具目录快照：不可变目录、版本路由与历史任务恢复"]
        T4_38["假模型测试的边界：验控制流不验模型智能与断言写法纪律"]
        T4_39["MCP 并发请求的响应关联：id 关联、乱序容忍与 Notification 无响应语义"]
        T4_40["自报能力的验证：manifest / Agent Card 只作发现、探针与产物验收分层"]
        T4_41["工具调用解析层：模型家族方言适配、结构化通道与三道执行前闸门"]
        T4_42["评测集分层：能力评测爬坡、回归评测防退步与评测饱和"]
        T4_43["评分器抗钻空子：目标行为 + 不变量判据与漏洞修复三道检查"]
        T4_44["评测任务规格：Task / Environment / Expected Outcome 三段分离与可复现性"]
        T4_45["模型收益与 Harness 收益的归因：2×2 交叉实验、交互项与噪声门槛"]
    end

    subgraph Tier5["Tier 5: 端侧推理与底层运行机制 (05.runtime-internals.md)"]
        T5_1["端侧硬件加速与 WebGPU / WASM 模型推理 (Transformers.js / WebLLM)"]
        T5_2["前端端侧本地 RAG 知识库系统 (递归重叠分块 / 余弦检索 / Prompt 组装)"]
        T5_3["长会话滑动窗口递归摘要与多级记忆管理 (Working Memory)"]
        T5_4["服务端 Prompt Caching 前缀对齐与端到端 KV-Cache 复用机制"]
        T5_5["长任务上下文腐化与行为漂移的检测与干预"]
        T5_6["工具失败重试风暴：退避抖动、熔断与重试预算"]
        T5_7["AGENTS.md 规则膨胀的分层治理与可执行化"]
        T5_8["多知识库 RAG 的检索式路由与跨库兜底"]
        T5_9["Agent 任务状态外置与断点续跑的一致性保证"]
        T5_10["长期记忆的隐私边界：分级准入与租户隔离"]
        T5_11["RAG 召回质量分层诊断与 Rerank 精排"]
        T5_12["Word/PDF 文档解析到向量库的五段入库流水线"]
        T5_13["vLLM 推理引擎：PagedAttention 分页与连续批处理吞吐"]
        T5_14["RAG 父子索引：小块检索、大块喂给的粒度解耦"]
        T5_15["Agent 记忆持久化分层：会话级 / 任务级 / 项目级与冲突更新"]
        T5_16["投机解码：draft-verify 无损加速与接受率收益"]
        T5_17["GraphRAG 图索引：Local / Global Search 与建图成本"]
        T5_18["KV Cache 压缩：量化、驱逐与低秩三条正交路线"]
        T5_19["向量索引结构：HNSW 分层图与 DiskANN 的 SSD 方案"]
        T5_20["FlashAttention：IO 感知的精确注意力与分块计算"]
        T5_21["语义缓存：相似度阈值、误命中风险与失效策略"]
        T5_22["Self-RAG：反思 token 与自适应检索时机"]
        T5_23["知识冲突消解：上下文与参数化记忆的三类冲突"]
        T5_24["Embedding 字段分工：语义字段入向量与结构化过滤的边界"]
        T5_25["个性化 RAG：用户画像注入检索链路的三个位置"]
        T5_26["上下文压缩的可验证性：禁止事项断言与任务回放回归"]
        T5_27["工具返回值的上下文预算：先定位再限量、截断显式告知与落盘留引用"]
        T5_28["代码检索 vs 向量 RAG：符号级精确匹配与语义召回的边界"]
        T5_29["记忆介质选型：Markdown 文件式记忆与向量库式记忆的分工"]
        T5_30["会话生命周期：压缩 / 清空 / 归档的语义边界与压缩的有损清单"]
        T5_31["MoE 推理部署：EP 与 TP 的切分、Prefill/Decode 粒度差与冗余专家"]
        T5_32["LightRAG 双层图谱检索与增量更新：与 GraphRAG 的路线差异"]
        T5_33["多跳检索：迭代检索的桥实体选择与查询分解"]
        T5_34["检索模型的非对称编码：短 query 与长 chunk 的可比性与分桶评测"]
        T5_35["向量索引版本切换与墓碑删除：原子换代与派生层失效传播"]
        T5_36["RAG 文档级访问控制：权限感知检索、默认拒绝与多租户隔离粒度"]
        T5_39["工具返回超预算的分层压缩：机械闸门前置与定点回读"]
        T5_40["本轮显式输入与历史记忆的冲突仲裁：权威级别、降级留痕与临时态"]
        T5_41["推理服务容量与并发拐点：KV Cache 显存决定上限与压测判据"]
        T5_42["思考预算：提示词管不住推理量，档位与硬上限由调度层给"]
        T5_43["记忆的离线巩固：以原始 transcript 为 ground truth 回溯校验与重写"]
        T5_44["意图路由分层：规则 → 微调小模型 → 大模型的降级与下沉门槛"]
        T5_45["记忆的遗忘与淘汰：TTL、聚类去重、衰减打分与制度性保留"]
        T5_46["文档切块策略与失效边界：语义/结构边界、超大单文档与上下文增强"]
        T5_47["记忆系统的度量：按能力轴拆解与召回率/精确率/错误引用率/成本四维拉扯"]
        T5_48["长期记忆的召回时机：显式依赖、任务依赖与实体命中三类触发源"]
    end

    subgraph Tier6["Practical Capstone: 白板手写实战 (coding.md)"]
        T6_1["手写 Agent 核心驱动循环 (ReAct Agent Loop)"]
        T6_2["手写 RAF 打字机平滑字符缓冲队列"]
        T6_3["手写纯前端轻量余弦相似度 RAG 检索器"]
        T6_4["手写 Human-in-the-Loop 异步安全拦截器"]
    end

    Tier0 ==> Tier1 ==> Tier2 ==> Tier3 ==> Tier4 ==> Tier5 ==> Tier6
```

---

## 核心能力矩阵与测评阶梯 (Assessment Rubrics)

结合**米勒能力金字塔（Miller's Pyramid）**与大厂职级定级标准，AI 智能工程能力阶梯划分如下：

| 认知阶梯 | 考核层级 (Bloom / Miller) | 初中级工程师 (20-30K) | 高级工程师 / 专家 (35-60K) | 资深架构师 / TL (70-150K+) |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 0: 概念基石** | 记忆/理解<br/>*Knows* | 知道 Token 大致代表单词，会简单调用 OpenAI API | 深刻理解 BPE 算法本质与 Next-Token 机制对状态机的影响，精通采样参数调优 | 掌握 Token 预算全局分配策略与长上下文降本增效架构设计 |
| **Tier 1: 大模型原理** | 理解/应用<br/>*Knows How* | 了解 Transformer 名词，知道大模型有时会胡说八道 | 掌握 Self-Attention 与多头注意力原理，精通 JSON Schema 严格模式与幻觉工程防御 | 掌握端侧向量空间与 Embedding 算法体系，设计高维表征与检索协议 |
| **Tier 2: 流式交互** | 应用/分析<br/>*Shows How* | 使用原生 EventSource 接收字符串并直接拼接 innerHTML | 掌握 `ReadableStream` 增量解码、Markdown AST 容错修补与平滑打字队列 | 架构大型 Generative UI 动态组件工厂，实现 Shadow DOM 样式沙箱与防 XSS 注入 |
| **Tier 3: 智能体工程** | 分析/综合<br/>*Does* | 仅能把 Agent 当作普通对话助手调用 | 熟练架构 Agent Harness 前端宿主，掌握 MCP/Skills/Subagents 扩展体系与 HITL 门禁 | 主导设计企业级复杂 AI DAG 工作流画布、支持多智能体协同、条件分支与分布式状态持久化 |
| **Tier 4: 协议与质量** | 评价 (Evaluate)<br/>*Does* | 会使用 Cursor / Copilot 辅助编写日常业务代码 | 熟练落地 MCP 协议客户端，设计严格的 Human-in-the-Loop 授权门禁 | 建立团队 Rules 规范资产库，推行 SDD 体系，在 CI 流水线落地 Eval 自动化评测 |
| **Tier 5: 端侧底层** | 评价/创造<br/>*DOK 4* | 了解端侧 AI 概念 | 掌握浏览器端 WebGPU / Transformers.js 推理，优化会话滑动窗口摘要 | 深入理解 Prompt Caching 前缀对齐与 KV-Cache 复用，实现纳秒级端云协同推理 |
| **Capstone 实战** | 白板演示<br/>*Shows How* | 了解 Agent 大致概念 | 能在 20 分钟内手写出可运行的 RAF 打字机队列与向量检索器 | 能够从零白板手写工业级 ReAct Agent Loop 状态机与 HITL 拦截管道 |

---

## 核心主题与考题索引 (Topic Index)

### [00. 核心概念与基石认知 (Core Concepts)](./00.concept.md)
- `{#p0-what-is-token-and-why}`：什么是 Token？为什么计算机与大模型不能直接处理字符，而要有 Token 的概念？
- `{#p0-what-is-llm-autoregressive}`：什么是大语言模型（LLM）？什么是自回归机制（Next-Token Prediction）？给传统前端带来了什么根本挑战？
- `{#p0-prompt-engineering-parameters}`：什么是 Prompt Engineering？System Prompt 与 User Prompt 有何区别？采样参数（Temperature / Top-P）如何影响输出？
- `{#p1-token-budget-window-management}`：前端在处理多轮长上下文交互时，如何设计合理的 Token 计量与动态预算管理机制？
- `{#p0-context-engineering-vs-prompt-engineering}`：什么是 Context Engineering？它和 Prompt Engineering 的边界在哪？为什么「上下文越多越好」是错的？

### [01. 大模型原理与前端认知 (LLM Basics & Principles)](./01.llm-basics.md)
- `{#p0-transformer-self-attention-for-fe}`：前端工程师需要了解的 Transformer 架构：什么是 Self-Attention（自注意力机制）？多头注意力（Multi-Head Attention）解决了什么？
- `{#p0-llm-hallucination-mitigation}`：为什么大模型会产生幻觉（Hallucination）？前端能从工程上做什么来防范和降低幻觉？
- `{#p0-structured-outputs-json-schema}`：什么是结构化输出（Structured Outputs）？为什么基于 JSON Schema / Zod 约束比纯自然语言 Prompt 更可靠？
- `{#p0-transformer-architecture-paradigms}`：BERT、GPT、T5 都基于 Transformer，三种架构范式的注意力掩码与训练目标有何本质区别？各自适合什么任务？
- `{#p0-llm-emergent-abilities-mirage}`：大模型的「涌现能力」是真的吗？为什么有研究认为它只是度量方式造成的假象？
- `{#p1-embedding-vector-search-basics}`：什么是 Embedding（向量嵌入）？向量空间与余弦相似度在前端语义搜索中是如何工作的？
- `{#p1-finetune-vs-rag-vs-prompt}`：为什么用微调做代码生成，而不是纯 prompt 或 spec coding？微调和 RAG 各适合什么场景？
- `{#p1-positional-encoding-rope}`：大模型怎么区分「猫追狗」和「狗追猫」？RoPE 旋转位置编码的原理与长上下文外推是怎么回事？
- `{#p1-llm-degenerate-repetition}`：模型输出变成「复读机」，同一句话反复刷屏，怎么定位原因并修掉？
- `{#p1-rlhf-reward-model-ppo}`：ChatGPT 里的强化学习是怎么实现的？为什么不直接拿人写的答案继续微调？
- `{#p1-lora-vs-qlora}`：LoRA 和 QLoRA 有什么区别？为什么 QLoRA 能在单张 48GB 显卡上微调 65B 模型？
- `{#p1-mha-mqa-gqa-kv-cache}`：多头注意力的 MHA、MQA、GQA 三种变体有什么区别？为什么 GQA 能让 KV Cache 显著变小？
- `{#p1-moe-sparse-expert-routing}`：混合专家模型（MoE）是怎么做到「总参数量很大、单次推理只激活一小部分」的？专家之间负载不均怎么办？
- `{#p1-scaling-laws-compute-optimal}`：Scaling Law 揭示了什么？为什么「模型越大越好」在算力预算固定时不成立？
- `{#p1-finetune-catastrophic-forgetting}`：微调后模型「原有能力退化」，怎么诊断和缓解？EWC、LwF、重放三种做法的原理分别是什么？
- `{#p1-sft-data-curation-quality}`：SFT 训练数据是越多越好吗？「1000 条高质量数据就够用」的说法成立吗？数据集该怎么构建？
- `{#p1-prenorm-rmsnorm-training-stability}`：原始 Transformer 用的是 Post-norm + LayerNorm，为什么现代大模型几乎都换成了 Pre-norm + RMSNorm？
- `{#p1-ssm-mamba-vs-transformer}`：SSM / Mamba 号称要取代 Transformer，它到底解决了什么问题、牺牲了什么？为什么主流 LLM 至今仍是 Decoder-Only Transformer？
- `{#p1-grpo-group-relative-policy-optimization}`：PPO 要额外训一个价值模型，DeepSeek 的 GRPO 怎么把它省掉？
- `{#p1-llama-1-2-3-generations-evolution}`：LLaMA 1、LLaMA 2、LLaMA 3 三代到底差在哪？为什么参数量总是 7B、13B、70B 这种数字？
- `{#p1-chain-of-thought-scale-threshold}`：Chain-of-Thought 提示法是怎么让模型分步推理的？为什么小模型用 CoT 反而更差？
- `{#p1-vlm-modal-alignment-clip-llava}`：多模态大模型（VLM）怎么把「图像」和「文本」对齐到一起？CLIP 的对比学习和 LLaVA 的视觉指令微调各解决了什么？
- `{#p1-hallucination-detection-faithfulness-metrics}`：线上大模型的回答经常「读起来对、其实在编」。除了在提示词里加防线，你打算怎么检测出它编没编？「事实性幻觉」和「忠实性幻觉」该怎么分，各自用什么指标度量？
- `{#p1-distillation-teacher-student-context-mismatch}`：蒸馏小模型时教师能看完整答案、学生只能看压缩上下文，会出什么问题？怎么修？
- `{#p1-grpo-entropy-collapse-and-dynamic-sampling}`：RL 训练时组内奖励方差趋近于 0、梯度消失，是哪里出了问题？Dynamic Sampling 和 Clip-Higher 分别在治什么病？
- `{#p1-self-hosted-llm-vs-cloud-api-tradeoff}`：公司要决定大模型是私有化部署还是直接调公有 API，这笔账该怎么算？

### [02. 流式交互与生成式 UI (Streaming & Generative UI)](./02.ui-interaction.md)
- `{#p0-ai-streaming-render}`：前端如何实现类似 ChatGPT 的打字机流式响应？SSE 与 Fetch ReadableStream 该如何选择？
- `{#p0-ai-stream-markdown-flicker}`：大模型流式输出 Markdown 时，如何避免代码块、公式与 Mermaid 图表解析闪烁？
- `{#p0-generative-ui-sandbox}`：什么是生成式 UI（Generative UI）？如何安全渲染模型动态生成的 React/Vue 组件并防止 XSS？
- `{#p1-ai-chat-tree-state}`：在大模型多轮分支对话交互中，复杂会话树状态机与撤销重试是如何设计的？
- `{#p0-streaming-concurrent-request-interrupt}`：流式回复还没输出完，用户又发来一条新消息，前端怎么打断、怎么排队、怎么保证最终渲染顺序？
- `{#p1-streaming-asr-partial-final}`：流式语音转写里，临时结果和最终结果有什么区别？前端怎么渲染才不会一直抖？
- `{#p1-sse-streaming-backpressure-flow-control}`：模型生成得比用户看得快，SSE 流式响应该怎么背压？下游读得慢时数据堆在哪？
- `{#p1-streaming-text-structured-mixed-ordering}`：大模型的流式响应里，文本增量和工具结果卡片是混着下发的、到达时刻还不一样，前端怎么保证渲染既不错位也不少块？
- `{#p1-streaming-terminal-state-incomplete-vs-complete}`：模型中途断流时，前端怎么区分「正常结束」「未完成」「失败」？为什么不能把半截内容补全成正常结果？
- `{#p1-sse-reconnect-resume-dedup-replay-log}`：SSE 断了之后怎么接回去？重连时怎么保证不重复、不丢消息，也不会重新触发一次任务？

### [03. 智能体工程与前端载体 (Agent Engineering & Harness)](./03.agent-engineering.md)
- `{#p0-what-is-agent-core-elements}`：什么是智能体（Agent）？Agent 的四大核心要素（LLM 大脑、规划 Planning、记忆 Memory、工具 Tools）是什么？
- `{#p0-mainstream-agents-comparison}`：业界主流的 Agent 产品与框架有哪些（Cursor / Claude Code / AutoGen / LangGraph / CrewAI）？它们的架构选型与适用场景是什么？
- `{#p0-agent-extension-mechanisms}`：Agent 主要的扩展手段有哪些？除了 Function Calling / Tool Use，MCP 协议、Skills 机制与 Subagent 多智能体协作是如何扩展 Agent 能力的？
- `{#p0-agent-frontend-harness}`：前端如何架构大模型 Agent 交互界面（Agent Harness）？ReAct 规划决策轨迹与思考链流式可视化？
- `{#p0-agent-hitl-guardrail}`：Agent 执行高风险工具（如删除文件、对外转账）时，前端如何设计 Human-in-the-Loop (HITL) 动态授权拦截门禁？
- `{#p0-ai-workflow-dag-canvas}`：如何设计类似 Dify / Coze 的可视化 DAG 工作流编排画布？拓扑排序与流式执行调试如何落地？
- `{#p0-agent-model-harness-equation}`：Agent = Model + Harness 这个等式怎么理解？Harness 到底决定了 Agent 的什么？
- `{#p0-agent-vs-skill-boundary}`：什么场景该做成一个专职 Agent，什么场景只需要一个 Skill？两者对上下文窗口的占用差多少？
- `{#p0-agent-autonomy-vs-workflow-orchestration}`：Agent 该完全自主决策，还是用固定 Workflow 编排？出现什么信号说明该切换？
- `{#p0-multi-agent-conflict-resolution}`：多个 Agent 并发协作时，如何处理调度冲突、输出冲突和子 Agent 失败？
- `{#p0-debate-agent-verification}`：让两个 Agent 互相挑错来提升准确性，怎么设计才不是「互相附和」？
- `{#p0-agent-sandbox-pool-scheduling}`：要同时跑上千个 Agent 沙箱实例，资源池和调度怎么设计？沙箱怎么选型？
- `{#p0-agent-timeout-and-user-interrupt}`：Agent 跑了 20 分钟还没结束，用户等不及了怎么停？超时该怎么设？
- `{#p0-multi-agent-stability-evaluation}`：让 Agent 多次执行同一个任务，结果时好时坏，怎么度量稳定性、定位漂移来源？
- `{#p1-agent-orchestrator-harness-runtime-layers}`：Agent、Orchestrator、Harness 和 Runtime 到底怎么分工？为什么要拆成四层？
- `{#p1-agent-trajectory-reward-credit-assignment}`：要训一个会调工具的 Agent，多步轨迹的 Reward 怎么设计？信号稀疏时信用怎么分配？
- `{#p1-agent-failure-attribution-small-model}`：线上 Agent 出现「指令遵循失败」，是模型能力不够还是工程没做好？怎么归因？
- `{#p1-agent-chain-latency-cost-optimization}`：一个 Agent 任务要串好几次模型调用和工具调用，延迟和成本都压不下来，怎么优化？
- `{#p1-agent-approval-execution-consistency}`：用户点了「确认」之后，怎么保证真正执行的内容和确认时看到的完全一致？审批后还能不能再调一次大模型？
- `{#p0-agent-prompt-injection-defense}`：Agent 把检索到的网页、邮件或工单内容喂给模型时，提示注入（Prompt Injection）怎么防？直接注入和间接注入有什么区别？
- `{#p1-agent-reflexion-verbal-reinforcement}`：Reflexion 的「语言化强化学习」和真正的权重更新有什么区别？Agent 怎么把失败经验变成下一次的成功？
- `{#p1-react-vs-plan-and-execute-architecture}`：Agent 的推理和行动该交错还是拆开？ReAct 和 Plan-and-Execute 两种架构怎么选？
- `{#p1-multi-agent-topology-coordinator-vs-swarm}`：多 Agent 协作该用中心协调者（Coordinator）模式还是自组织（swarm）模式？Claude Code 的 agent teams 官方是怎么设计的？
- `{#p1-multi-agent-handoff-message-contract}`：多 Agent 之间交接任务时，消息该带哪些字段？为什么不能把另一个 Agent 的「已批准」当成用户授权？
- `{#p1-agent-skill-granularity-model-portability}`：一个 Agent 系统该把能力切成几个 Skill？换了底层大模型，这些 Skill 还能直接用吗？
- `{#p1-agent-credential-isolation-tool-authz}`：Agent 要调公司的订单 API，但 Key 只能待在执行层。你怎么设计这条链路，保证密钥既不进模型上下文、也不进日志，同时用户 A 的请求绝对读不到用户 B 的数据？
- `{#p1-agent-edit-concurrency-cas}`：Agent 改文件时，怎么保证不会把用户刚改的内容覆盖掉？
- `{#p1-agent-self-evolution-data-quality}`：Agent 想做自进化，喂给它的进化数据从哪来？怎么判断一条轨迹算高质量，进化产物又该怎么评估？
- `{#p1-agent-trajectory-to-training-dataset}`：线上攒了十万条 Agent 轨迹，怎么清洗成能拿去微调的数据集？
- `{#p1-dedicated-tool-contract-vs-universal-shell}`：为什么不直接给 Agent 一个万能 Shell，而要拆成 Read / Grep / Glob / Edit 这些专用工具？
- `{#p1-planner-executor-tool-visibility}`：Planner 不知道执行层有哪些工具，怎么制定出真正能执行的计划？
- `{#p1-agent-async-status-consistency-levels}`：Agent 长任务在前端显示的状态和服务端真实状态可能对不上，一致性等级该怎么定，各级又要怎么兜底？
- `{#p1-claude-code-permission-modes-rule-precedence}`：Agent 执行高风险工具时，权限规则该按什么顺序判定？deny / ask / allow 的优先级和权限模式怎么设计？
- `{#p1-graph-engineering-control-graph-vs-knowledge-graph}`：面试官问「Graph Engineering」，他到底在问什么？它和 GraphRAG 的图是一回事吗？
- `{#p1-skill-conflict-arbitration-and-version-governance}`：团队里攒了三十个 Skill，两个 Skill 的规则打架了，Agent 该听谁的？Skill 改了一版怎么证明它没变差？
- `{#p1-agent-security-eval-set-release-gate}`：Agent 上线前的安全评测集该怎么设计？只测「忽略之前指令」这类样本够吗？
- `{#p1-agent-reviewer-generator-shared-blindspot}`：审核 Agent 和生成 Agent 用了同一个模型，怎么发现它们有一致的盲点？
- `{#p1-agent-compliance-redline-deterministic-guard}`：为什么合规红线要用关键词这类确定性规则拦截，而不是写进提示词让大模型自己识别？
- `{#p1-multi-agent-delegation-depth-cycle-guard}`：多 Agent 互相委派时，怎么限制委派深度、防止任务在 Agent 之间来回踢？
- `{#p1-ai-data-deletion-right-to-erasure}`：用户要求删除自己的数据时，检索索引、缓存、评测集和已经训练进模型的部分分别要怎么处理？
- `{#p1-agent-loop-termination-signal-precedence}`：自己用 Java 写一个基础 Agent Loop：模型返回的 tool_calls 和「最终回答」同时存在时，循环该以哪个为准？
- `{#p1-multi-agent-token-economics-and-when-not-to-scale}`：多 Agent 系统比单 Agent 贵十几倍 token，什么时候这钱才值得花？怎么算这笔账？
- `{#p1-agent-redaction-audit-forensics-chain}`：敏感数据脱敏后就查不出问题了怎么办？脱敏、取证和审计这条链怎么设计才不丢可排查性？
- `{#p1-agent-sandbox-abstraction-vs-container-isolation}`：Agent 要执行模型生成的代码时，「沙箱」这层抽象应该长什么样？Docker 容器能直接当沙箱用吗？
- `{#p1-model-editing-vs-memory-store}`：让模型记住一个新事实，该改权重还是改记忆？「受控编辑」到底受什么控？
- `{#p1-agent-plan-mode-readonly-planning-contract}`：Agent 的 Plan Mode 和直接开干有什么区别？为什么规划阶段要把工具权限收紧成只读？计划写完之后怎么交接给执行？
- `{#p1-agent-computer-use-vs-structured-interfaces}`：Computer Use 是怎么让模型操作电脑的？什么场景该用它、什么场景该改用 API 或 DOM？本地跑和云端跑有什么差别？
- `{#p1-agent-identity-vs-user-identity-delegation-audit}`：Agent 该用用户身份办事，还是用自己的身份办事？这两种身份混了会出什么事？

### [04. 协议生态与质量工程 (Protocols & Ecosystem)](./04.protocols-ecosystem.md)
- `{#p0-mcp-protocol-frontend}`：Model Context Protocol (MCP) 协议在前端是如何工作的？它与传统 Function Calling 有什么区别？
- `{#p0-ai-coding-quality-gate}`：团队引入 Cursor / Copilot / Claude Code 后，前端团队如何建立代码质量审查门禁（Quality Gate）与防范幻觉？
- `{#p0-spec-driven-development}`：什么是规格驱动开发（Spec-Driven Development, SDD）？如何通过规则资产库约束大模型生成符合架构的代码？
- `{#p1-ai-eval-benchmark}`：如何搭建大模型应用与 Agent 的自动化评测（Eval）体系？指标如何量化与持续回归？
- `{#p0-eval-badcase-feedback-loop}`：线上真实 bad case 怎么自动回流成评测集？修好一类之后怎么发现其他场景退化了？
- `{#p0-llm-as-judge-bias-calibration}`：为什么让 Agent 自己给自己打分总是偏乐观？LLM-as-a-Judge 怎么用才可信？
- `{#p0-model-routing-fallback}`：大小模型怎么路由？混合路由的兜底与限流怎么设计？
- `{#p0-mcp-progressive-tool-discovery}`：工具定义把上下文窗口占满了：20 个工具每个都要写描述和示例，prompt 过长怎么办？
- `{#p0-eval-metric-bleu-ndcg-selection}`：BLEU、ROUGE 这类 n-gram 指标为什么不能用来评 LLM 的生成？什么场景才轮到 NDCG？
- `{#p0-agent-process-metrics-prm}`：只看最终答案能判断 Agent 好不好吗？过程指标该怎么设计，PRM 和结果评测差在哪？
- `{#p1-a2a-agent-interop-protocol}`：A2A（Agent2Agent）协议是怎么让两个 Agent 对话的？它和 MCP 到底怎么分工？
- `{#p1-agent-skill-routing-eval}`：Agent 到底怎么判断该用哪个 Skill？怎么设计测试集来度量这个路由准不准？
- `{#p1-asr-wer-downstream-metric-gap}`：ASR 的 WER 明明降下来了，为什么下游任务的准确率反而可能下降？
- `{#p1-agent-public-benchmark-selection}`：Agent 能力的公开基准该怎么选？GAIA、SWE-bench、AgentBench、WebArena 各自测的是什么？
- `{#p1-llm-observability-tracing-genai-semconv}`：LLM 应用上线后怎么排查问题？AI 应用的可观测性和普通 Web 服务有什么不一样，OpenTelemetry 的 GenAI 语义约定到底约定了什么？
- `{#p1-generative-model-eval-diversity-fidelity}`：我们要把文生图模型接进产品，评测该怎么做？FID、CLIP Score、人类偏好分别测的是什么？「多样性」和「准确性」又各自用什么指标量？
- `{#p1-parallel-tool-call-execution-semantics}`：模型一次返回多个工具调用时，这些调用该怎么执行？结果要怎么回填，某一个失败了又该怎么办？
- `{#p1-tool-input-validation-and-parameter-clarification}`：模型发起的工具调用缺参数、或者参数不合法，Agent 怎么把它变成一次可恢复的纠错？
- `{#p1-mcp-tool-contract-business-api-wrapping}`：公司已有的报表接口要封装成 MCP 工具给模型调，入参出参该怎么设计，才能让模型不调错？
- `{#p1-mcp-streaming-vs-full-response-tradeoff}`：MCP 服务端该返回完整 JSON 还是 SSE 流，这个选择在高并发下分别要付出什么代价？
- `{#p1-mcp-tasks-async-tool-execution}`：工具调用是同步的，那慢服务怎么调？MCP 的 tasks 扩展给出了什么答案？
- `{#p1-agent-eval-set-construction-overfitting}`：自建 Agent 评测集该怎么造？数据集从哪来、怎么切分，为什么对着评测集调优会让分数虚高？
- `{#p1-mcp-stateful-tools-explicit-handle}`：MCP Server 要跨多次工具调用保持状态，设计者说「协议里没有 session」，那状态该放哪儿？
- `{#p1-mcp-tool-contract-evolution-compatibility}`：MCP Server 升级了工具定义，老客户端还在跑，这时怎么保证不炸？工具改了名模型还能找得到吗？
- `{#p1-code-review-agent-metric-credibility}`：Code Review Agent 的准确率是 43.8%，这个数字能信吗？团队里换个人标，结果会不会对不上？
- `{#p1-tool-selection-funnel-metrics}`：Agent 接了上千个工具，怎么知道它每次都挑对了那个？只看最终任务成功率，能定位是哪一环出了问题吗？
- `{#p1-coding-agent-patch-base-commit-merge}`：代码 Agent 生成的补丁落到目标分支时，遇上「打补丁之后目标分支又变了」怎么办？
- `{#p1-rag-context-precision-recall-metric-semantics}`：RAG 检索侧要同时看 Context Precision 和 Context Recall，它们的口径差别在哪？只报一个数会漏掉什么？
- `{#p1-ai-code-review-merge-decision-criteria}`：AI 生成的代码测试全通过了，为什么还不能直接合并？「可以合并」的判定依据有哪些？
- `{#p1-agent-unattended-auto-acceptance-gate}`：线上要求全流程自动化、不能依赖人工审核，怎么保证 Agent 的产出稳定可靠？
- `{#p1-agent-change-impact-ablation-evidence}`：你说这个改动带来了效果提升，怎么证明提升真的是它带来的，而不是别的改动？
- `{#p1-model-confidence-probability-calibration}`：模型返回的 confidence 为什么不能直接当成「它有多确定」？概率校准怎么做？
- `{#p1-agent-canary-release-shadow-traffic}`：Agent 上线后怎么灰度？影子流量、回放测试、金丝雀分析和回滚判据怎么组合？
- `{#p1-tool-interface-selection-cli-mcp-api-ai-friendly}`：同一个能力要开放给模型，封装成普通 API、MCP 工具还是 CLI 更好？怎么判断一个工具接口对模型是不是「友好」的？
- `{#p1-mcp-tool-danger-annotations-and-quantity-limits}`：MCP 工具没有危险度字段：合法权限被用到异常的程度、对象和节奏上，怎么兜底？
- `{#p1-tool-registry-metadata-contract-and-dynamic-discovery}`：工具注册中心的元数据该怎么设计，才能支持动态发现又不会被任意调用？
- `{#p1-open-responses-multi-provider-api-interop}`：同一个 Agent 要同时接 OpenAI、Anthropic、Gemini 三家的模型，接口互操作该怎么做？Open Responses 规范解决了什么、没解决什么？
- `{#p1-tool-catalog-snapshot-run-consistency}`：动态加载工具时，怎么保证一次 Agent 运行里的工具定义不会中途漂移？
- `{#p1-agent-fake-llm-testing-boundary}`：用假模型（Fake LLM）测 Agent，能验证什么、不能验证什么？断言该写在哪一层？
- `{#p1-mcp-concurrent-request-correlation}`：MCP 客户端并发发多个请求，响应乱序回来怎么对上号？
- `{#p1-agent-self-declared-capability-verification}`：Agent 之间靠 manifest / Agent Card 互相发现能力，可那些都是对方自己写的。凭什么信？怎么验证对方「说自己能做」是真的？
- `{#p1-tool-call-parser-model-specific-dialect}`：为什么不同模型需要不同的 Tool Call Parser？解析层怎么设计才不会被当成真实行动？
- `{#p1-agent-eval-suite-layering-capability-regression}`：Agent 评测集怎么分层？能力评测、回归评测与安全评测各自回答什么问题？
- `{#p1-eval-grader-integrity-anti-gaming}`：Agent 评测得分高就说明它做对了吗？怎么验证评测器本身可靠、防止被测系统钻评分空子？
- `{#p1-agent-eval-task-spec-environment-outcome}`：一条评测任务要怎么写才可复现？Task Spec、Environment Spec、Expected Outcome 各管什么？
- `{#p1-agent-model-vs-harness-factorial-attribution}`：你说升级模型让 Agent 变强了，怎么证明这笔收益来自模型，而不是 Harness 改动、评测口径漂移或者任务集变简单？

### [05. 端侧推理与底层运行机制 (Runtime & Internals)](./05.runtime-internals.md)
- `{#p1-browser-webgpu-llm}`：浏览器端侧如何运行轻量大模型？WebGPU 与 Transformers.js / WebLLM 的底层推理机制是什么？
- `{#p0-rag-frontend-knowledge-base}`：前端如何构建端侧本地 RAG 系统？文档分块、客户端 Embedding 与余弦相似度检索是如何落地的？
- `{#p1-agent-memory-context-compression}`：Agent 长会话场景下，面对有限的上下文窗口，如何设计多级记忆管理与滑动压缩机制？
- `{#p1-context-compaction-verification-replay}`：上下文压缩把老对话压成摘要之后，怎么验证「没压坏」？
- `{#p0-prompt-caching-kv-cache-optimization}`：什么是 Prompt Caching（前缀缓存）与 KV-Cache 状态优化？静态与动态上下文编排如何降低首字时延（TTFT）与成本？
- `{#p1-kv-cache-compression-quantization-eviction}`：KV Cache 越用越大，有哪些压缩手段？量化、驱逐和低秩压缩各自是怎么做的？
- `{#p0-long-task-context-decay-drift}`：长任务跑久了，上下文会「腐化」、行为会「漂移」，怎么检测和干预？
- `{#p0-agent-retry-storm-backoff}`：工具失败后重试，为什么容易演变成「重试风暴」？退避与熔断怎么设计？
- `{#p0-agents-md-context-bloat}`：AGENTS.md / 规则文件越写越长，效果反而变差，怎么治理？
- `{#p0-rag-intent-routing-multikb}`：意图判断不准时，RAG 怎么保证检索到正确的知识库，而不是检索错库？
- `{#p0-agent-state-recovery-resume}`：服务或容器重启后，Agent 的任务状态怎么恢复？任务执行到一半中断，怎么做到断点续跑？
- `{#p0-agent-memory-privacy-boundary}`：记忆和个性化：如何让 Agent 长期记住用户习惯，又不泄漏隐私？
- `{#p0-rag-recall-quality-rerank}`：RAG 召回质量怎么判断？召回不好该调什么参数，重排序怎么做？
- `{#p0-rag-doc-parse-index-pipeline}`：企业知识问答要把 Word、PDF 灌进向量库，文档解析到入库的中间流程到底怎么走？
- `{#p1-vector-index-hnsw-vamana-diskann}`：向量检索上亿条数据时，HNSW、DiskANN 这类图索引是怎么工作的？内存和 SSD 怎么取舍？
- `{#p1-vllm-paged-attention-batching}`：vLLM 是怎么把推理吞吐做上去的？PagedAttention 和 Continuous Batching 分别解决了什么瓶颈？
- `{#p1-flashattention-io-aware-exact-attention}`：FlashAttention 为什么能把注意力算得快？它说的「IO 感知」到底指什么？
- `{#p1-agent-memory-persistence-layers}`：Agent 的记忆怎么持久化？会话级、任务级、项目级怎么分层？提取和冲突更新怎么处理？
- `{#p1-rag-parent-child-index}`：RAG 流程中为什么要引入父子索引？「小块检索、大块喂给模型」是怎么权衡的？
- `{#p1-speculative-decoding-draft-verify}`：投机解码（Speculative Decoding）是怎么用小模型给大模型「打草稿」加速的？为什么它不会改变输出分布？
- `{#p1-graphrag-local-global-search}`：GraphRAG 和向量 RAG 到底差在哪？什么场景该建图索引，什么时候用传统 RAG 就够了？
- `{#p1-semantic-cache-similarity-threshold-false-hit}`：语义缓存（Semantic Cache）是怎么用相似度命中回答的？阈值怎么定，误命中怎么办？
- `{#p1-self-rag-adaptive-retrieval-reflection-tokens}`：RAG 是不是检索得越多越好？Self-RAG 怎么让模型自己决定要不要检索？
- `{#p1-rag-parametric-knowledge-conflict}`：RAG 检索到的内容和大模型自己「知道」的不一致时该信哪个？冲突要怎么消解？
- `{#p0-rag-embedding-field-design-vs-filter}`：商品库做 RAG 时，标题、类目、价格这些字段该拿哪个去做 embedding？为什么价格这种数值字段不该进向量？
- `{#p1-personalized-rag-user-profile-injection}`：同一个问题，不同用户应该得到不同答案——个性化 RAG 怎么做？用户画像该注入到检索链路的哪一环？
- `{#p1-agent-tool-result-context-budget}`：工具一次返回了 10MB 内容，怎么在不撑爆上下文的前提下把信息取回来？
- `{#p1-code-retrieval-vs-vector-rag}`：代码检索该用向量 RAG 还是精确匹配？Claude Code 为什么没有给代码仓库建向量索引？
- `{#p1-agent-memory-markdown-vs-vector-store}`：Agent 的长期记忆为什么有人用 Markdown 文件维护？它和 RAG 在用途、检索方式、更新成本上差在哪？
- `{#p1-agent-session-lifecycle-compact-reset}`：Agent 的会话什么时候该压缩、什么时候该清空重开？两种操作各自会丢掉什么，怎么让用户感觉不到「失忆」？
- `{#p1-moe-ep-tp-prefill-decode-deployment}`：MoE 模型上线时，专家并行（EP）和张量并行（TP）该怎么切？为什么预填充和解码的切法差一个量级？
- `{#p1-lightrag-dual-layer-incremental-graph-rag}`：LightRAG 和 GraphRAG 有什么区别？双层图谱与增量更新解决了什么？
- `{#p1-rag-multi-hop-iterative-retrieval}`：RAG 遇到「A 公司的 CEO 毕业院校是哪所」这种依赖型问题，召回不到答案时该怎么办？多跳检索和查询分解怎么设计？
- `{#p1-short-query-long-chunk-asymmetric-embedding}`：用户只输入了五个字，而文档块有两百字，这两种文本的向量能直接拿来比吗？
- `{#p1-vector-index-version-switch-tombstone}`：知识库里的文档改版了，旧向量什么时候失效？直接删掉重建，线上查询会读到一半新一半旧的数据吗？
- `{#p1-tool-output-overflow-layered-compression}`：一次工具调用就返回 500K，而模型上下文只有 200K，连用来做压缩的小模型也读不下这个结果，这该怎么处理？
- `{#p1-live-request-vs-stored-memory-conflict}`：用户在这一轮说的话和历史记忆里记的事实冲突了，Agent 该听哪个？为什么不能把它交给模型自己判断？
- `{#p1-claude-code-cache-layering-and-lookback}`：Claude Code 的缓存是怎么分层的？为什么删掉中间几轮对话后，下一轮依然还能命中 KV Cache？
- `{#p1-rag-permission-aware-retrieval-access-control}`：RAG 知识库要按人隔离，权限过滤该放在哪一层？让模型自己在提示词里注意别越权行不行？
- `{#p1-inference-service-capacity-kv-cache-concurrency}`：推理服务的并发上限到底由什么决定？压测怎么找到最佳并发数？
- `{#p1-inference-batch-invariance-determinism}`：用了 vLLM 加速之后，模型的输出和不用加速时对不上，是哪里变了？批处理、量化、chunked prefill 分别怎么影响结果的确定性？
- `{#p1-doc-update-mq-vs-scheduled-job}`：知识库的文档要自动更新，为什么用消息队列承接而不是直接在定时任务里跑？两者的代价分别是什么？
- `{#p1-doc-update-idempotency-and-version-ordering}`：文档更新的任务并发执行时，怎么保证同一份文档不会互相覆盖？幂等和版本控制各管什么？
- `{#p1-multimodal-doc-parsing-cross-modal-retrieval}`：PPT、图文混排 PDF 这类多模态文档灌进知识库，解析层要额外做什么？把图片转成文字描述再向量化会引入什么新问题？
- `{#p1-agent-thinking-budget-harness-control}`：模型的「思考预算」该怎么管？为什么「少思考多执行」写在提示词里没用，必须由调度层设上限？
- `{#p1-agent-memory-offline-consolidation-dreaming}`：Agent 的记忆只靠交互中累积够吗？为什么还要在交互之外做一次「巩固」，拿原始对话记录反过来校验记忆？
- `{#p1-agent-intent-routing-layering-and-downshift}`：Agent 怎么判断用户意图？用大模型、用 skill 规则还是微调小模型？什么时候该把路由「下沉」？
- `{#p1-agent-memory-forgetting-and-eviction-policy}`：Agent 的记忆库越写越大，怎么决定「忘掉什么」？TTL、衰减淘汰和制度性保留怎么配合？
- `{#p1-rag-chunking-strategy-and-failure-boundary}`：RAG 知识库的文档只能按固定 token 数切块吗？面对超长文档、混排表格和代码，切块策略该怎么选？
- `{#p1-agent-memory-eval-metrics}`：Agent 的记忆系统怎么证明「真的有用」？度量口径要拆成哪几个维度？
- `{#p1-agent-memory-recall-timing}`：长期记忆什么时候该召回？按需检索的触发时机怎么设计？

### [实战白板与综合手写 (Coding Practice)](./coding.md)
- `{#p0-coding-agent-loop}`：手写实现一个包含工具调用与终止条件的最小 Agent 运行时循环（Agent Loop）？
- `{#p0-coding-typing-buffer}`：手写实现一个平滑打字机缓冲队列（Smooth Typing Buffer Queue）？
- `{#p0-coding-rag-cosine-search}`：手写实现纯前端带重叠窗口（Overlap）的递归文档切分与余弦相似度检索器？
- `{#p0-coding-hitl-interceptor}`：手写实现基于 Promise 控制反转模式的 Human-in-the-Loop 授权拦截管理器？
