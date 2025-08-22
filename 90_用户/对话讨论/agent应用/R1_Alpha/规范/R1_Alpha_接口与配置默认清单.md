# R1 Alpha · 接口与配置默认清单

配置默认（Defaults）
- graph_sync.flush_enabled = false（默认关闭提交，仅允许 dry-run）
- golden_notes.reserved_pct = 0.08（8% 预算保留）
- golden_notes.top_n = 5（Top-5 注入策略）
- dag.readonly = true（仅只读展示与执行高亮）
- dry_run.panel = "right"
- token_budget.warn_threshold = 65000（预警）
- token_budget.hard_limit = 70000（硬限制，禁止提交）

主要接口（MVP）
- POST /golden_notes/add { title, body, tags, priority }
- GET  /golden_notes/list?limit=5&order=priority
- POST /context/inject { note_ids: [] }
- POST /context/remove { note_id }
- POST /context/dry_run { conversation_id }
- GET  /workflow/dag?conversation_id=xxx（只读）
- POST /message/edit { message_id, new_text }
- DELETE /message/{message_id}
- GET  /token/estimate?conversation_id=xxx（返回 show_tokens 与 billable_tokens）

日志字段（Logging）
- prompt_id, user_id(匿名), variant(A/B), token_usage(show,billable), latency_ms, outcome, score, timestamp
- 重要事件：note_add, note_inject, dry_run_generate, flush_attempt(blocked), message_edit, message_delete, token_over_warn, token_over_hard

UI微文案（片段）
- “请先进行 Dry-Run 以了解影响范围。GraphSync 提交默认关闭。”
- “超过 65,000 tokens 将触发预警；达到 70,000 tokens 将禁止提交。”
- “DAG 当前仅提供只读视图与执行高亮。”

---
## 接口详情与示例（R1最小实现）

1) POST /golden_notes/add
- Request
```
{
  "title": "优先证据：Neo4j迁移风险",
  "body": "将现有CSV导入前需校验关系去重……",
  "tags": ["neo4j","risk"],
  "priority": 1
}
```
- Response 201
```
{
  "note_id": "gn_2025_0001",
  "created_at": "2025-08-21T10:15:00Z"
}
```

2) GET /golden_notes/list?limit=5&order=priority
- Response 200
```
{
  "items": [
    {"id":"gn_2025_0001","title":"优先证据…","body":"…","tags":["neo4j"],"priority":1,"created_at":"2025-08-21T10:15:00Z"}
  ],
  "limit": 5,
  "order": "priority"
}
```

3) POST /context/inject
- Request
```
{ "note_ids": ["gn_2025_0001","gn_2025_0002"] }
```
- Response 200
```
{
  "injected_count": 2,
  "context_token": {
    "show_tokens": 4120,
    "billable_tokens": 3850,
    "reserved_pct": 0.08,
    "warn_threshold": 65000,
    "hard_limit": 70000
  }
}
```

4) POST /context/remove
- Request
```
{ "note_id": "gn_2025_0001" }
```
- Response 200
```
{ "removed": true, "remaining": 1 }
```

5) POST /context/dry_run
- Request
```
{ "conversation_id": "c_123" }
```
- Response 200
```
{
  "estimated_writes": 12,
  "affected_nodes": 24,
  "affected_relationships": 31,
  "cypher_examples": [
    "MATCH (n:Note {id:'gn_2025_0001'}) RETURN n LIMIT 1",
    "MERGE (u:User {id:'u_anon'})-[:REFERENCES]->(n)"
  ],
  "budget": { "show_tokens": 5100, "billable_tokens": 4800, "warn_threshold": 65000, "hard_limit": 70000 },
  "actions": { "can_flush": false, "can_export": true }
}
```

6) GET /workflow/dag?conversation_id=xxx
- Response 200（只读）
```
{
  "nodes": [
    {"id":"step_ingest","label":"接收输入","state":"done"},
    {"id":"step_retrieve","label":"检索证据","state":"in_progress"}
  ],
  "edges": [
    {"from":"step_ingest","to":"step_retrieve"}
  ]
}
```

7) POST /message/edit
- Request
```
{ "message_id":"m_1001", "new_text":"请重新考虑上下文预算…" }
```
- Response 200
```
{ "updated": true, "token_recalc": { "show_tokens": 5200, "billable_tokens": 4900 } }
```

8) DELETE /message/{message_id}
- Response 204（推荐）或 200
```
{ "deleted": true, "token_recalc": { "show_tokens": 4700, "billable_tokens": 4410 } }
```

9) GET /token/estimate?conversation_id=xxx
- Response 200
```
{
  "show_tokens": 5300,
  "billable_tokens": 5000,
  "reserved_pct": 0.08,
  "warn_threshold": 65000,
  "hard_limit": 70000,
  "allowed_actions": ["dry_run","export_json"],
  "blocked_actions": ["flush"]
}
```

---
## 错误码与返回体约定
- 统一错误体
```
{ "error_code": "TOKEN_OVER_HARD", "message": "达到70,000硬限制，已阻止提交。", "hint": "请移除部分上下文或仅执行Dry-Run/导出。" }
```
- 常见错误码
  - VALIDATION_FAILED（字段缺失/类型错误）
  - TOKEN_OVER_WARN（仅提示，不阻止动作）
  - TOKEN_OVER_HARD（硬限制，阻止提交/flush）
  - FLUSH_DISABLED（flush默认关闭）
  - NOT_FOUND（资源不存在）
  - CONFLICT（并发/版本冲突）

---
## 日志结构定义与示例（Logging）
- 字段与类型
  - prompt_id: string
  - user_id: string|null（匿名）
  - variant: string（“A”/“B”）
  - token_usage: object { show: number, billable: number }
  - latency_ms: number
  - outcome: string（“success”/“blocked”/“error”）
  - score: number|null
  - timestamp: ISO8601 string
  - event: string（note_add/note_inject/dry_run_generate/flush_attempt/message_edit/message_delete/token_over_warn/token_over_hard）
  - meta: object（可选扩展：ids、counts、reason等）
- 示例
```
{
  "event":"dry_run_generate",
  "prompt_id":"p_789",
  "variant":"A",
  "token_usage":{"show":5100,"billable":4800},
  "latency_ms": 320,
  "outcome":"success",
  "timestamp":"2025-08-21T10:32:11Z",
  "meta": { "estimated_writes":12, "affected_nodes":24 }
}
```

---
## 默认值与边界规则（Clarifications）
- reserved_pct=0.08：四舍五入到整数token；阈值比较以billable_tokens为准；UI同时显示show/billable。
- golden_notes.list 排序：优先priority升序，其次created_at升序；默认limit=5，最大不超过10。
- dry_run 返回示例条数：cypher_examples最多展示3条；可导出完整JSON。
- dag.readonly=true：仅状态高亮与详情抽屉；禁止增删改节点与连线。
- flush_enabled=false：所有提交尝试均返回FLUSH_DISABLED，并记录 flush_attempt 事件（outcome=blocked）。

---
## UI微文案与状态规范（R1）
- 空态
  - 黄金笔记列表空："暂无黄金笔记。添加后可注入上下文并参与推理。"
  - Dry-Run空："尚未生成Dry-Run。请选择上下文后点击‘生成Dry-Run’。"
- 预警/禁用
  - 预警条："已达 {percent}% 上下文预算（{billable_tokens}/{warn_threshold}）。建议精简或仅Dry-Run。"
  - 硬限制："达到70,000 tokens 硬限制，已禁止提交。"
- 禁用态提示
  - 提交按钮："GraphSync 提交在R1默认关闭，请使用Dry-Run或导出JSON。"
- 成功/失败
  - 注入成功："已注入 {count} 条黄金笔记。"
  - 移除成功："已移除 1 条，剩余 {remaining}。"
  - 错误统一："{message}（错误码：{error_code}）。"

---
## 预算条状态机（State Machine）
- 状态集：OK → WARN → HARD → OK（随token下降可回退）
- 判定基于 billable_tokens：
  - OK: billable_tokens < warn_threshold
  - WARN: warn_threshold ≤ billable_tokens < hard_limit
  - HARD: billable_tokens ≥ hard_limit
- 进入/退出规则：
  - 任何编辑/删除/注入/移除动作触发即时recalc；
  - 抖动平滑：采用EMA(α=0.3)对估算值平滑，仅用于UI显示，不影响硬阈值判定；
  - 当从HARD降至WARN/OK时，解除禁用并展示“已解除硬限制”的轻提示。
- UI动作门控：
  - OK: 允许 dry_run / 导出；flush 仍禁用（R1默认）。
  - WARN: 允许 dry_run / 导出；强调预警提示；flush 仍禁用。
  - HARD: 禁止提交类动作；仅允许 dry_run / 导出 / 调整上下文。

---
## Top-N 与 reserved_pct 语义
- Top-N 计算：
  - 以 priority升序、created_at升序 选取前N条；
  - 若显式选择的note_ids超出Top-N，仍允许注入，但在预算条说明中标注“超额选择”；
  - N 的默认值5，允许UI下拉为 [3,5,8,10]（R1仍以5为默认）。
- reserved_pct=0.08：
  - 计算公式：effective_limit = floor(hard_limit * (1 - reserved_pct))；
  - 预算判定仍以原阈值（warn/hard）进行，但UI提示注明“保留8%给系统开销”。
  - 四舍五入：所有展示token向整数取整；日志保留原始浮点估算（最多1位小数）。

---
## Dry-Run 导出JSON模式（Schema）
```
{
  "version": "r1.alpha",
  "conversation_id": "c_123",
  "estimated_writes": 12,
  "affected": { "nodes": 24, "relationships": 31 },
  "examples": ["MERGE (u:User {id:'u_anon'}) ..."],
  "budget": {
    "show_tokens": 5100,
    "billable_tokens": 4800,
    "warn_threshold": 65000,
    "hard_limit": 70000,
    "reserved_pct": 0.08
  },
  "selection": {
    "top_n": 5,
    "selected_note_ids": ["gn_2025_0001"],
    "exceed_topn": false
  },
  "timestamp": "2025-08-21T11:10:00Z"
}
```
- 校验：所有字段必填；examples≤3条；selected_note_ids 可空数组。

---
## Flush 行为说明（R1）
- flush_enabled=false：
  - 所有 /flush 或等效提交动作返回 403 + { error_code:"FLUSH_DISABLED" }；
  - 记录日志事件 flush_attempt，outcome=blocked，meta含 reason:"disabled_by_default"。
- 配置变更（仅内部）：当显式开启flush时，仍要求先有一次dry-run成功结果，且两次间隔不超过10分钟，否则提示“dry-run过期”。

---
## 可访问性与快捷键（基线）
- 全局：
  - Alt+/ 聚焦全局搜索；
  - Alt+D 打开Dry-Run面板；
  - Alt+N 新增黄金笔记；
  - Alt+K 打开快捷键帮助。
- 焦点顺序：从左侧治理→中部内容→右侧面板；Tab/Shift+Tab 完整覆盖；
- ARIA：按钮提供aria-label；预算条状态以aria-live=polite播报WARN/HARD变化。

---
## i18n 键全量映射与占位变量

- 说明：以下键覆盖当前R1已用微文案（含四个线框内嵌的 SpecNotes），提供 zh-CN 与 en-US 文案，并列出插值变量要求。

## i18n 新增（A/B 对比）
以下键为新增差异映射（不覆盖既有键）。

```json
{
  "zh-CN": {
    "ab.compare.title": "A/B 对比",
    "ab.compare.select.prompt": "请选择左侧与右侧的 Dry-Run 快照进行对比",
    "ab.compare.empty": "暂无可对比的快照",
    "ab.compare.ready": "对比就绪：{left_ts} vs {right_ts}",
    "ab.compare.diff.counts": "节点 Δ{node_delta}，关系 Δ{edge_delta}",
    "ab.compare.left.label": "A 版本（{left_ts}）",
    "ab.compare.right.label": "B 版本（{right_ts}）",
    "ab.compare.view.toggle": "只看差异",
    "ab.compare.export.success": "差异摘要已导出",
    "ab.compare.copy.success": "示例已复制",
    "ab.compare.nochange": "无差异"
  },
  "en-US": {
    "ab.compare.title": "A/B Compare",
    "ab.compare.select.prompt": "Select left and right Dry-Run snapshots to compare",
    "ab.compare.empty": "No snapshots to compare",
    "ab.compare.ready": "Compare ready: {left_ts} vs {right_ts}",
    "ab.compare.diff.counts": "Nodes Δ{node_delta}, Edges Δ{edge_delta}",
    "ab.compare.left.label": "Version A ({left_ts})",
    "ab.compare.right.label": "Version B ({right_ts})",
    "ab.compare.view.toggle": "Show differences only",
    "ab.compare.export.success": "Diff summary exported",
    "ab.compare.copy.success": "Example copied",
    "ab.compare.nochange": "No differences"
  }
}
```

```
{
  "zh-CN": {
    "budget.warn": "已达 {percent}% 上下文预算（{billable_tokens}/{warn_threshold}）。",
    "budget.hard": "达到 {hard_limit} tokens 硬限制，已禁止提交。",
    "budget.released": "已解除硬限制。",
    "flush.disabled": "GraphSync 提交在R1默认关闭，请使用Dry-Run或导出JSON。",
    "dryrun.empty": "尚未生成Dry-Run。请选择上下文后点击‘生成Dry-Run’。",
    "dryrun.success": "Dry-Run 生成成功。估算写入 {estimated_writes}，涉及节点 {nodes}、关系 {relationships}。",
    "dryrun.export_success": "已导出 Dry-Run JSON。",
    "dryrun.copy_examples": "示例查询已复制到剪贴板。",
    "notes.empty": "暂无黄金笔记。添加后可注入上下文并参与推理。",
    "notes.exceed_topn": "已选择超过Top-N（{selected}/{top_n}），可继续Dry-Run，但可能触发预算预警。",
    "notes.add_success": "已添加 1 条黄金笔记。",
    "notes.delete_confirm": "确认删除该笔记？此操作不可撤销。",
    "notes.inject_success": "已注入 {count} 条黄金笔记。",
    "dag.readonly.hint": "当前为只读模式：可查看状态与日志，不支持编辑。",
    "dag.status.in_progress": "执行中…",
    "dag.status.failed": "执行失败，查看详情。",
    "dag.status.pending": "等待执行。",
    "msg.edit_success": "消息已更新，已重新估算预算。",
    "msg.delete_success": "消息已删除，已重新估算预算。"
  },
  "en-US": {
    "budget.warn": "You are at {percent}% of context budget ({billable_tokens}/{warn_threshold}).",
    "budget.hard": "Reached the hard limit {hard_limit} tokens. Submissions are disabled.",
    "budget.released": "Hard limit released.",
    "flush.disabled": "GraphSync submit is disabled by default in R1. Use Dry-Run or export JSON.",
    "dryrun.empty": "No Dry-Run yet. Select context and click 'Generate Dry-Run'.",
    "dryrun.success": "Dry-Run generated. Estimated writes {estimated_writes}, nodes {nodes}, relationships {relationships}.",
    "dryrun.export_success": "Dry-Run JSON exported.",
    "dryrun.copy_examples": "Example queries copied to clipboard.",
    "notes.empty": "No Golden Notes yet. Add some to inject context into reasoning.",
    "notes.exceed_topn": "Selected more than Top-N ({selected}/{top_n}). You can proceed to Dry-Run, budget warning may trigger.",
    "notes.add_success": "Added 1 Golden Note.",
    "notes.delete_confirm": "Delete this note? This action cannot be undone.",
    "notes.inject_success": "Injected {count} Golden Notes.",
    "dag.readonly.hint": "Read-only mode: view status and logs; editing is not supported.",
    "dag.status.in_progress": "In progress…",
    "dag.status.failed": "Execution failed. See details.",
    "dag.status.pending": "Pending.",
    "msg.edit_success": "Message updated. Budget re-estimated.",
    "msg.delete_success": "Message deleted. Budget re-estimated."
  }
}
```

### 插值变量定义
- percent: integer [0,100]，显示向整数取整；计算自 billable_tokens/warn_threshold * 100，取 min(100, …)。
- billable_tokens: integer ≥ 0；显示为整数；日志可带小数1位。
- warn_threshold: integer ≥ 0。
- hard_limit: integer ≥ 0。
- count: integer ≥ 1。
- selected: integer ≥ 0。
- top_n: integer ≥ 1。
- estimated_writes: integer ≥ 0。
- nodes: integer ≥ 0。
- relationships: integer ≥ 0。

### 规范与回退
- 命名规范：以功能域为前缀（budget./dryrun./notes./dag./msg./flush.）。
- 变量占位：统一使用花括号 {var}，不得混用 %s 或 {0} 形式。
- 缺失回退：优先使用 zh-CN；若 zh-CN 缺失且 en-US 存在，则回退 en-US；否则显示 "[missing key: <key>]"。
- 插值校验：缺失变量时拒绝渲染并输出错误日志 i18n_interpolation_error（含 key、missing_vars）。