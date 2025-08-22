# Web AI 对话创作界面 PRD（V1.0）

本PRD定义：以“上下文治理工程”为核心，打造现代、稳定、可扩展的Web AI对话创作界面。默认绑定预置系统+规则Agent（Context-Orchestrator），支持三层提示词、强文件治理、子Agent编排、自然语言工作流、以及一键接入Neo4j的图谱增强模式。先行交付PRD，再进入开发。

—
## 1. 目标与范围
- 目标：提供高级现代UI与强上下文治理，面向工程/产品/学术/小说写作；设置本Agent为默认Agent。
- 范围：对话界面、提示词体系、模型与API、Agent与MCP、文件治理、上下文与Token治理、子Agent协作、工作流、渲染与交互、非功能性。
- 依赖：默认启用本地“伪图谱”，当复杂度达标时提示“一键接入Neo4j”。

—
## 2. 用户与场景
- 目标用户：架构师、产品经理、研究者、作者。
- 核心场景：工程评审、PRD共创、既有项目优化、文档重构、论文结构化、剧情一致性。

—
## 3. 功能需求（对应关切）
1) 对话UI：现代简约、细节与层次清晰；亮暗主题；一致的留白、动效与可访问性（键盘、读屏）。
2) 三层提示词：规则类提示词（全局受保护）、系统提示词（会话级）、角色定义提示词（用户填写，可模板化）。
3) 模型与API：支持 Kimik2、Gemini（含自定义中转地址）、GLM4.5、Deepseek、Qwen；独立“模型管理”标签页，支持密钥/路由/速率策略与健康检查。
4) Agent与MCP：内置VSCode式文件系统管理，稳定读写本地文件；可通过MCP工具或内置工具双路径操作；统一错误处理与回退；在对话中读写与调用工具丝滑串联。
5) 拖拽上传：支持文件与图片上传、预览与基础校验。
6) Token显示：显示当前上下文Token总量与预算条，编码感知（按模型编码统计）。
7) 对话编辑与删除：
   - 编辑后自动重发API；
   - 删除后弹窗确认：清空其后的对话、上传、图谱写入与读写内容的引用，并重新计算上下文Token；
   - 每条对话打点“上下文Token计数”。
8) 多开子Agent窗口：支持标签与并排视图；每个Agent拥有独立上下文、模型与参数，互不干扰；可选择共享特定“证据卡/文件集/图谱路径”。
9) 自定义模型参数：温度、top_p、频率惩罚、presence惩罚、max_tokens、stop、JSON Mode等。
10) 自然语言工作流（NL→DAG）：
    - 例：A写→B审→C终审→回A，循环至达成“轮数/审查阈值”；
    - 支持广播消息与状态同步；提供Dry-run清单与可回放“工作流卡”。
11) 输出渲染：默认Markdown；支持代码块高亮、Mermaid、图表渲染与导出（md/pdf/html）。
12) 窗口伸缩与结构化视图：
    - 面板可伸缩；
    - AI结构化输出（章节/证据/风险/待办）可折叠/展开；
    - 常规对话/代码/图表采用分层样式。
13) 其他优化：
    - 上下文质量评分（相关性/覆盖/新鲜度/冲突率）；
    - 冲突检测与修复建议；
    - 缓存与渐进加载；
    - 流式响应与增量渲染；
    - 离线降级（伪图谱、文件只读）。
14) 先PRD后开发：本稿即V1.0基线，用于驱动设计与实现。
15) 上下文治理面板（静态画像+可选复测）：
    - 位置：主界面左侧侧栏，默认可折叠/固定；复测按钮位于面板底部；
    - 面板内容：
      - 安全窗口（Safe Window）：来源于模型画像（官方文档/用户填入）+ 安全余量 + 输出预留；只读显示；
      - 预算条（分层）：系统/策略/工具轨迹、用户历史与关键指令、检索知识/资料、其他；支持占比调节与Last-K设置；
      - 策略开关：轻模式（静态画像）/ 自动模式（预留，默认关闭）；
      - 可选“复测”按钮：默认关闭，仅在异常或模型切换时一键触发一次性非落盘复测；
      - 状态提示：接近阈值（>95%）进入保守裁剪；显示已裁剪片段计数与类型；
      - 隐私模式：默认开启，不写本地日志；
    - 交互：
      - 调整各层占比后，实时重算预算并在下一条消息生效；
      - 点击“复测”仅更新内存态治理参数，不改变历史对话。

16) 黄金上下文待办（Golden TODO）：
    - 位置：左侧侧栏，紧邻“上下文治理面板”下方；可折叠/固定；支持快捷键唤起（如 Alt+T）。
    - 核心特性：
      - 永远纳入黄金上下文：作为固定层参与编排，不受一般裁剪影响；保留独立预算 reserved_golden_todo_pct（默认 5–10%，可调）。
      - CRUD 与排序：新建/编辑/删除/拖拽排序；状态（open/doing/done）、优先级（P0/P1/P2）、标签（tags[]）、截止（due）、负责人（owner，可选）。
      - 关联绑定：可绑定消息、文件片段、证据卡，生成 Anchor（source_type=Todo）与 Association 关系，便于检索与回链。
      - 压缩策略：当预算不足时，对 done 或低优先项做标题级摘要保留（title+status），仅保留关键信息；open/P0 优先完整纳入。
      - 作用域：支持会话级与Agent窗口级两种清单，默认会话级；窗口级在并排多Agent时互不干扰。
    - 交互：
      - 顶部快速添加输入框（Enter 新建，Shift+Enter 换行）；复用模板（可选）。
      - 行内编辑、复选框切换状态、拖拽排序；筛选器（全部/进行中/已完成、P0/P1/P2）。
      - 悬浮统计：当前黄金待办Token估算与占用比例；>95% 预警提示。
    - 编排：
      - 发送前，Orchestrator 从黄金待办中选择 Top-N（open+高优先），按结构化块（[title|status|due|links]）摘要进预留预算；执行“后载入覆盖前态”。
      - 若黄金层仍溢出，触发最小摘要（title+status）并提示用户调整预算或完成低优先项。
    - 隐私：隐私模式下，黄金待办仅存于内存态；导出时可选择脱敏（隐藏描述，仅保留title/hash）。
    - 默认参数与快捷语法（建议，可在设置页调整）：
      - 预算与注入：reserved_golden_todo_pct=8%；Top-N=5；注入顺序：[系统/策略/工具轨迹] > [黄金待办] > [历史对话] > [检索知识]。
      - 清单范围：include_scope=session（会话级），可切换为agent（窗口级）；summarize_done=true（默认对已完成项做标题级摘要）。
      - 快捷键：Alt+T 打开快速添加；Enter 新建；Shift+Enter 换行；Ctrl+K 绑定最近选中消息/片段为Anchor；Ctrl+↑/↓ 行内调优先级。
      - 快速添加语法：
        - #标签（例：#重构 #风险）；@负责人（例：@Alice）；!优先级（!P0|!P1|!P2）；^截止（^2025-08-31 或 ^明天17:00）。
        - 粘贴消息ID/选择片段后按 Ctrl+K 自动建立 todo→anchor 关联；多链接以空格分隔。
      - 告警阈值：when 黄金层占用 >95% 触发UI预警并建议用户归档/降低优先级；可在设置中调整阈值。

—
## 4. 上下文治理与Neo4j接入
- 分层检索：文档级→标题/节级→片段级→图谱级；自动重排与证据卡化。
- 触发提示“上图”条件（任一满足）：跨文档引用≥15且涉及文档≥5；需追溯≥3跳；关键术语≥50且互引比≥0.25；Token压力>60%仍冗余>0.35。
- 一键接入：填写地址/认证→建最简Schema→批量注入→回显子图与路径过滤；未接入时保留伪图谱能力。

### 4.1 上下文治理规范（默认Agent）
- 模式：静态阈值画像为主，复测为可选按钮（默认关闭）。
- 模型画像字段（用户填入或官方文档预置）：model_name、input_window_tokens、output_cap_tokens(可选)、tokenizer_type(可选)、safety_headroom_pct、reserved_output_pct、layer_budget_pct。
- 预算与编排：
  - SafeWindowBudgeter：可用输入预算 = input_window_tokens × (1 − safety_headroom_pct) − reserved_output_pct；
  - Context Orchestrator：后载入覆盖前态；按优先级裁剪；保证结构闭合（JSON/Markdown代码块）。
- 回退策略（无主动探针）：
  - 异常短或未闭合 → 自动重发结构闭合补全 → 仍异常则降档或分块问答；
  - 多次异常 → UI提示提高安全余量或减少检索份额。
- 可选复测按钮：
  - 触发条件：模型切换/明显异常/人工点击；
  - 行为：一次性非落盘复测，仅更新内存态治理参数，不影响历史消息；
  - UI：在“上下文治理面板”内显示，默认关闭。

### 4.2 Neo4j演进接口预留（Anchor-Fragment-Association）
- 最简Schema（节点与关系）：
  - Anchor{anchor_id, source_id, source_type(Document/Message), offset_start, offset_end, hash, anchor_type, created_at}
  - Fragment{fragment_id, source_uri, content_hash, lang, tokens, created_at}
  - Association{assoc_id, anchor_id, fragment_id, relation_type(mentions/evidence_of/relates_to), score, provenance, created_at}
  - 关系： (Anchor)-[:MENTIONS]->(Fragment), (Fragment)-[:RELATES_TO]->(Fragment), (Anchor)-[:EVIDENCE_OF]->(Message/Claim)
- 隐私与不落盘：privacy_mode 开启时仅写入hash/offset/统计，不写原文；保留本地“伪图谱”镜像，字段一致，后续一键迁移。
- 接口预留（GraphSyncAdapter）：
  - stage_nodes(nodes[]) / stage_edges(edges[])：将原子化“锚点-片段-关联”放入暂存区（内存态）；
  - dry_run()：返回拟入图计数与样例，供UI审阅；
  - flush()：提交到Neo4j；rollback()：撤销最近一次提交。
  - 连接配置：neo4j_uri、username、password/api_token、database、routing_policy；默认不填写即保持伪图谱。
  - 提交流程与开关：默认启用 stage/dry_run；提交（commit/flush）由 graph_sync.flush_enabled 控制（默认 false）。当开关开启时，UI 显示“提交”按钮并记录 batch_id；未开启时仅允许暂存与预览/回滚。
- 事件与时机：复用 graph_sync 事件，新增 mode 字段：stage/dry_run/commit；触发于 message_edit、message_delete、governance_update 后的“证据卡”稳定时。
- 检索与编排对接：
  - 检索：优先 Anchor→Fragment（同文档/跨文档）的候选集合；支持 by offset、by hash、by term；
  - 编排：候选片段按关联评分与预算配额排序；保留“后载入覆盖前态”；回写“已引用”标记到 Association.provenance。
- 迁移路径：当接入Neo4j后，运行一次全量 stage→dry_run→commit，将伪图谱镜像入库；此后双写（伪图谱/Neo4j）由开关控制。

### 4.3 黄金上下文待办编排与入图
- 编排优先级：黄金待办作为固定层参与预算，优先级仅次于“系统/策略/工具轨迹”，高于“历史对话/检索知识”。
- 预算对齐：使用 reserved_golden_todo_pct 确保最小可用上下文；默认纳入 Top-N（按优先级与新鲜度），其余触发摘要压缩。
- 入图策略：
  - 将每条待办建模为 Anchor（source_type=Todo，fields：todo_id、title_hash、created_at）。
  - 与被绑定的片段/证据形成 Association（relation_type：relates_to/evidence_of，score 基于引用频次与上下文相关度）。
  - 回写编排结果到 Association.provenance.used=true，并记录本次消息的 message_id 以便回放。
- 去重与一致性：title_hash + owner + scope 作为去重键；当内容变更时追加版本号 rev，旧版标记 archived，不自动入图。
- 审计与回滚：可选 batch_id 汇总同一批次入图；支持 rollback(batch_id)。
- 隐私：privacy_mode=on 时仅写 hash/offset/tokens，不写原文描述；伪图谱与Neo4j保持同构字段，支持一键迁移。

## 5. 工作流可视化与调试（只读DAG画布）
- 目的：将 NL→DAG 的工作流以只读流程图展示，辅助 Dry-run 与实际执行时的调试。
- 生成与渲染：
  - 自动从工作流定义解析 DAG，MVP 采用 Mermaid 流程图/有向图渲染（只读）；当节点较多时支持缩放与拖拽平移；
  - 技术演进预留：Cytoscape.js/ELK 布局用于后续交互式编辑（非MVP）。
- 执行态高亮（Dry-run/Run）：
  - 节点状态：idle（灰）、running（蓝动效）、success（绿）、failed（红）、skipped（灰斜纹）、cached（紫边）；
  - 边缘状态：按已走通路径加粗；失败路径显示红色。
  - 回放：Dry-run 完成后可回放执行顺序。
- 节点详情抽屉：
  - 点击节点右侧拉出抽屉：显示输入/输出摘要、证据卡引用、Token 消耗、耗时、错误信息（如有）；
  - 提供“复制为工作流卡”和“导出 JSON”。
- 事件：
  - 新增 workflow_run 细粒度事件：node_start/node_success/node_failed/node_skipped；聚合为一次 Run 的 timeline；
  - 与 graph_sync 事件分离，二者可并存。
- 权限与隐私：隐私模式下抽屉中隐去原文，仅显示 hash/统计。
- 默认：DAG 画布默认开启（只读），入口位于工作流定义区域下方；可折叠。

## 6. 黄金笔记（Golden Notes）与注入策略（升级自“黄金待办”）
- 定义：将“黄金待办”泛化为“黄金笔记（Golden Notes）”，支持类型：[TODO], [ASSUMPTION], [PRINCIPLE], [CONSTRAINT]；兼容现有待办，默认映射为 [TODO]。
- 位置与交互：沿用原黄金待办侧栏；新增“类型筛选”与“类型标记”；快捷键不变（Alt+T 等）。
- 预算与注入：
  - 预留预算 reserved_golden_notes_pct（默认 8%）；优先级：系统/策略/工具轨迹 > 黄金笔记 > 历史对话 > 检索知识；
  - 选择策略：按 Scope（session|agent）+ 类型权重 + 新鲜度 + 相关性 选 Top-N 注入；
    类型权重默认：CONSTRAINT 1.0、PRINCIPLE 0.9、ASSUMPTION 0.8、TODO 0.7；可在设置页调整；
  - 当溢出时，先对低权重/过期条目做标题级摘要保留。
- 内容模型：
  - GoldenNote{note_id, type, title, body?, priority(P0|P1|P2?), tags[], owner?, due?, scope, anchors?, created_at, updated_at, rev}
  - 兼容：保留 GoldenTodo 实体，运行时迁移为 note(type=TODO)。
- 入图策略（与 GraphSync 一致）：
  - Anchor（source_type=Note）与 Association 建立关联；记录 provenance.used 与 message_id；
  - 隐私模式下仅写 hash/offset/tokens。
- 快速语法：
  - 以方括号声明类型：[TODO] 修复 token 统计；[ASSUMPTION] tokenizer 与模型一致；[PRINCIPLE] 单一事实来源；[CONSTRAINT] 输出<=8k tokens；
  - 其余语法沿用 #/@/!/^。
- 兼容性与迁移：
  - 现有“黄金待办”不删除；UI 文案显示“黄金笔记（含待办）”；设置页提供一键迁移开关（默认自动映射）。

### 6.1 Agent能力评估与A/B测试（MVP最小闭环）
- 目标：对同一任务并排比较两个配置（Agent/提示词/模型），输出关键指标，辅助持续优化。
- 流程：选择 A 与 B → 并行执行 → 并排结果 → 指标条（Token 消耗、总耗时、证据卡覆盖率、人工评分占位）→ 导出/收藏最佳。
- 指标定义：
  - token_in/token_out、总耗时、错误率、证据卡覆盖率（被引用证据卡/候选）、可读性/相关性人工评分（1–5，占位不落盘）。
- UI：在多 Agent 并排视图中提供“开启 A/B”按钮；结果区上下对齐字段并高亮差异。
- 埋点：新增 metrics 事件，记录上述指标；默认隐私模式下仅记录统计，不落原文。
- 限制：MVP 不提供统计看板，仅导出单次对比报告（JSON/Markdown）。

—
## 7. 数据与事件
- 实体：Conversation/Message/Attachment/EvidenceCard/Workflow/GraphNode/GraphEdge/GoldenTodo。
- 治理状态（内存态，不落盘）：
  - GovernanceState{safe_window,budget_plan,orchestration_strategy,fallback_state,privacy_mode,
    golden_todo_config{reserved_pct,max_items,include_scope(session|agent),summarize_done:boolean}}
- 黄金待办实体（内存态为主，可选导出）：
  - GoldenTodo{todo_id, title, description, status(open|doing|done), priority(P0|P1|P2), tags[], due?, owner?, scope(session|agent),
    anchors?[{source_id, source_type, offset_start?, offset_end?, hash?}], created_at, updated_at, rev}
- 事件：
  - 基础：message_edit、message_delete、token_recalc、upload_attach、graph_sync、workflow_run、governance_update、probe_retest(optional)。
  - 待办：todo_create、todo_update、todo_delete、todo_reorder、todo_link_anchor、golden_todo_budget_update（触发重算并通知 Orchestrator）。

### 7.1 设置与默认值建议
- 上下文治理（默认Agent）：
  - safety_headroom_pct: 0.08（8%）
  - reserved_output_pct: 0.15（15%）
  - history_last_k: 8（默认保留最近8条消息，超出部分按预算裁剪）
  - layer_budget_pct（相对可用输入预算）：system_strategy_tools 0.10；golden_todo 0.08；history 0.42；retrieval 0.35；other 0.05
- 黄金上下文待办（Golden TODO）：
  - golden_todo_config：{reserved_pct: 0.08, max_items: 50, top_n_inject: 5, include_scope: session, summarize_done: true, alert_threshold: 0.95}
  - 快捷键：Alt+T（打开）、Enter（新建）、Shift+Enter（换行）、Ctrl+K（绑定Anchor）、Ctrl+↑/↓（调优先级）
- 图谱联动（GraphSync）：
  - stage_on: true；dry_run_on: true；flush_enabled: false（开关位于 设置→图谱/GraphSync）
  - batch_id_enabled: true（用于审计与回滚）

### 7.2 证据卡生命周期管理
- 状态：Active | Archived | Superseded（记录 superseded_by: card_id）。
- 默认检索：仅 Active；提供“显示历史版本”开关，开启后联同 Archived 与 Superseded 链路展示。
- 事件：evidence_create、evidence_update、evidence_archive、evidence_supersede。
- 编排规则：当存在 Superseded 链时，优先选择链尾（最新）作为候选；可回溯显示被替代历史。
- 隐私：隐私模式下仅保留内容 hash/统计，不落原文。
- UI 提示：证据卡右上角显示状态标签；Superseded 卡片提供“跳转到最新”链接。

—
## 8. 里程碑与验收
- M1：UI骨架、三层提示词、模型管理、文件系统管理、Token显示、编辑/删除闭环。
- M2：多子Agent窗口、NL→DAG工作流、证据卡跨Agent共享。
- M3：一键接入Neo4j、复杂项目实测、上下文质量评分与冲突修复。
- 验收：
  - 删除对话后上下文Token准确重算，相关派生数据清空；
  - 启用图谱后Token占用下降且相关性提高；
  - 三类子Agent在真实资产库上产出可审计结果。
  - 黄金待办：侧栏支持快速添加/行内编辑/拖拽排序/筛选，快捷语法（#/@/!/^）可用；隐私模式下不落盘。
  - 黄金待办注入：默认Top-N=5条被完整注入，其余按最小摘要策略；当预算不足时正确降级且UI有明确提示；绑定Anchor后可在dry_run中看到入图样例。