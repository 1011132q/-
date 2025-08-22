# R1 Alpha · 一键测试用例草案

总体约束
- 所有输出严格≤70,000 tokens；JSON必须闭合、无截断（参考 90_用户/token测试/一键测试.md）。
- 异常/分支同样产生闭合JSON，包含 error 字段与建议步骤。

场景用例
1) 黄金笔记端到端
- 前置：Top-N=5，reserved_pct=0.08
- 步骤：新增两条笔记→排序→注入上下文→dry-run→查看示例→导出JSON
- 断言：注入顺序与Top-N一致；dry-run列出受影响节点/关系；导出JSON闭合且≤70k

2) 预算预警与硬限制
- 前置：构造大上下文
- 步骤：生成dry-run→显示预算条；尝试提交（flush关闭）
- 断言：≥65k出现预警；≥70k无法提交，仅可导出或调整；尝试提交记录为 flush_attempt(blocked)

3) 编辑/删除触发重算
- 步骤：编辑最近一条消息→观察预算条变化；删除一条消息→再次观察
- 断言：token估算更新，显示与计费并列；日志包含 message_edit/message_delete 事件

4) DAG只读高亮
- 步骤：触发一次任务执行→打开DAG视图
- 断言：当前节点以“进行中”颜色高亮；节点抽屉含输入输出摘要、耗时、日志链接

输出格式
- 测试器要求：所有导出均提供闭合JSON，包含用例ID、时间戳、结果、度量（token、时延、错误）与版本信息。

---
## 一键测试标准输出JSON结构（供测试器校验）
- 规范
```
{
  "suite_id": "R1_ALPHA_2025_08_21",
  "run_id": "run_0001",
  "case_id": "C01_GOLDEN_NOTES_E2E",
  "timestamp": "2025-08-21T10:40:00Z",
  "version": "r1.alpha.v0.2",
  "result": "pass|fail|blocked",
  "metrics": {
    "show_tokens": 5100,
    "billable_tokens": 4800,
    "latency_ms": 320
  },
  "limits": { "warn_threshold": 65000, "hard_limit": 70000 },
  "artifacts": [
    { "type":"json", "name":"dry_run_payload", "path":"./artifacts/dry_run_c01.json" }
  ],
  "errors": [
    { "error_code": "TOKEN_OVER_HARD", "message": "…", "hint": "…" }
  ]
}
```
- 校验要点
  - 所有数值字段为number；时间为ISO8601；result取值限定；errors可空数组但字段齐全。

---
## 追加用例 5) 隐私与日志一致性
- 前置：user_id匿名化开启；flush_enabled=false
- 步骤：完成一次dry-run与一次消息编辑；导出日志切片
- 断言：
  - 日志记录 event=dry_run_generate 与 message_edit；
  - user_id为空或掩码；
  - 若尝试提交，返回 FLUSH_DISABLED，且一并记录 flush_attempt(outcome=blocked)。
- 输出：提供闭合JSON，含日志条目数量与关键字段采样。

## 追加用例 6) 上下文注入/移除闭环
- 前置：至少2条黄金笔记；reserved_pct=0.08，top_n=5
- 步骤：
  1) 执行 context.inject 选择多条笔记；
  2) 执行 context.remove 移除其中1条；
  3) 生成 dry-run 并查看受影响集合与预算；
  4) 导出 dry-run JSON。
- 断言：
  - UI 成功提示使用已登记键 notes.inject_success；
  - 会话上下文集合与UI标识一致（被移除项从已注入列表消失）；
  - dry-run 中 selection.selected_note_ids 与实际注入集合一致；
  - 日志包含 note_inject 与（如有）note_remove 事件，含变更前后计数；
  - 导出 JSON 闭合、≤70k；artifacts 列出 dry_run_payload 路径。
- 输出（示例字段）：
  - case_id: C06_CONTEXT_INJECT_REMOVE
  - metrics: { show_tokens, billable_tokens, latency_ms }
  - artifacts: [ { type:"json", name:"dry_run_payload", path:"./artifacts/dry_run_c06.json" } ]

## 追加用例 7) A/B 对比差异导出
- 前置：存在两次 dry-run 结果（A、B），时间间隔<10分钟
- 步骤：
  1) 打开对比视图，选择 A 与 B；
  2) 切换“只看差异”；
  3) 导出差异摘要 JSON；
  4) 复制示例。
- 断言：
  - i18n 键存在并可渲染：ab.compare.ready / ab.compare.view.toggle / ab.compare.export.success / ab.compare.copy.success；
  - 差异摘要包含 left_ts、right_ts、node_delta、edge_delta；
  - 当无差异时显示 ab.compare.nochange；
  - 导出 JSON 闭合、包含最小字段集且≤70k；
  - artifacts 包含 ab_diff_summary 路径。
- 输出（示例字段）：
  - case_id: C07_AB_DIFF_EXPORT
  - artifacts: [ { type:"json", name:"ab_diff_summary", path:"./artifacts/ab_diff_c07.json" } ]

## 追加用例 8) 可访问性与快捷键
- 前置：应用运行在默认布局；屏幕阅读器可用
- 步骤：
  1) 通过键盘 Tab/Shift+Tab 遍历焦点：左→中→右→Footer；
  2) 使用快捷键 Alt+D 打开 Dry-Run 面板、Alt+N 新增笔记、Alt+K 打开帮助；
  3) 触发预算状态变化（模拟或通过编辑/删除），观察 aria-live 播报；
  4) 验证只读DAG的可达性属性与节点浏览；
  5) 汇总可达性检查结果。
- 断言：
  - 焦点顺序符合规范；
  - 快捷键生效且不与系统保留键冲突；
  - 预算 WARN/HARD 切换有 aria-live=polite 播报；
  - 无可交互写操作出现在只读DAG；
  - 所有提示均来自 i18n 键表，无硬编码文案。
- 输出（示例字段）：
  - case_id: C08_ACCESSIBILITY_AND_SHORTCUTS
  - metrics: { focus_traps: 0, shortcut_success: true }
  - artifacts: 可为空或附上可达性扫描报告路径

---
## 附加断言与边界用例（增强自动化置信度）

### A. 预算条抖动平滑（EMA）
- 步骤：连续3次注入/移除，制造 billable_tokens 跳变：48000 → 66000 → 64000。
- 预期：
  - UI显示的tokens应随EMA(α=0.3)平滑，有滞后但不越Hard阈值误报；

### B. Dry-Run 导出字段最小化
- 目标：在不影响可读与校验的前提下，确保导出字段集最小。
- 断言：artifacts 对应 JSON 中不包含未用字段；示例数≤3。

### C. A/B 差异空态
- 构造 A 与 B 完全一致；断言显示 ab.compare.nochange，且导出为空差异列表。

### D. Flush 关闭路径
- 任何写操作提交尝试均记录 flush_attempt(outcome=blocked)，无真实写入。

### E. Top-N 与 exceed_topn
- 注入超过 top_n；dry-run 的 selection.exceed_topn=true，且有 i18n.notes.exceed_topn 提示。

### F. WARN→HARD→WARN 状态迁移
- 预期：
  - WARN：按钮可用，出现警示提示但不阻断
  - HARD：按钮可用且不触发写库；若系统统一在 HARD 隐藏写操作，仅保留只读导出/复制
- UI/i18n 校验：
  - 预算提示键存在（budget.warn / budget.hard），A/B 文案键存在且可渲染

---
## 设计-实现一致性检查（SpecNotes ⇄ i18n）

### S01_SPECS_TO_I18N_KEYS
- 目标：确保线框内嵌的 SpecNotes 键全部存在于 i18n 资源表中。
- 操作：
  1) 解析 R1_Alpha 目录下 *.svg 文件，读取 id^=SpecNotes- 的 <desc> JSON；
  2) 提取所有 { key:"..." } 值；
  3) 对照《接口与配置默认清单》的 i18n 键映射章节；
  4) 生成缺失/多余/占位变量不一致的差异报告。
- 期望输出（JSON）：
```
{
  "suite_id": "R1_ALPHA_2025_08_21",
  "case_id": "S01_SPECS_TO_I18N_KEYS",
  "timestamp": "2025-08-21T12:00:00Z",
  "version": "r1.alpha.v0.3",
  "result": "pass|fail",
  "diff": {
    "missing_keys": ["notes.exceed_topn"],
    "orphan_keys": ["notes.legacy_unused"],
    "placeholder_mismatch": [
      {"key":"budget.warn","spec":["percent","billable_tokens","warn_threshold"],"i18n":["billable_tokens","warn_threshold"]}
    ]
  },
  "artifacts": [ { "type":"json", "name":"specs_i18n_diff", "path":"./artifacts/specs_i18n_diff.json" } ]
}
```

### S02_I18N_FALLBACK_AND_INTERPOLATION
- 目标：验证回退策略与插值变量完整性。
- 操作：
  - 解析《接口与配置默认清单》的 i18n 映射；
  - 检查 zh-CN 与 en-US 键集合一致性；
  - 对所有文案执行变量插值模拟（以占位符名构造样例），确保无残留 {var}；
  - 检查是否触发 fallback；如有，收集 fallback_used_keys；
  - 输出差异与报告 JSON（artifacts）。
- 期望：
  - 无 zh_only_keys / en_only_keys；
  - placeholder_mismatch_zh_en 为空；
  - render_errors 为空；
  - fallback_used_keys 为空。