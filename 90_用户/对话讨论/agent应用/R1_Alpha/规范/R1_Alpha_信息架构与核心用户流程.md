# R1 Alpha 信息架构（IA）与核心用户流程（CUFs）

版本：r1.alpha.v0.3  
范围：治理面板（入口与全局状态）、黄金笔记、GraphSync Dry-Run、DAG只读、消息编辑/删除闭环、预算条预警/硬限制、A/B 对比（最小可用）

## 1. 信息架构（IA）

- 全局结构
  - Header：会话名称、预算条（只读）、全局快捷键提示（?）
  - 主区：
    - 左侧：黄金笔记（Top-N 列表 + 新建入口）
    - 中央：消息区（消息编辑/删除、上下文注入标识）
    - 右侧：GraphSync 工具区（Dry-Run 卡片、导出/复制、DAG只读状态提醒）
  - Footer：日志指示灯（最近一次操作结果）、可达性跳转锚点（跳至黄金笔记/消息区/Dry-Run）

- 关键对象与关系（数据层）
  - 会话 Session：包含消息、上下文注入集、预算状态（OK/WARN/HARD）
  - 黄金笔记 GoldenNote：可增删改查；有排序（默认按 updated_at DESC），受 Top-N 与 reserved_pct 约束
  - 消息 Message：可编辑/删除，操作受预算 gating；编辑后触发日志
  - Dry-Run：对 GraphSync 变更的试算结果（只读 JSON + 摘要），可导出；有过期时间戳（例如 15 分钟）
  - DAG（只读）：对应 Dry-Run 或最近一次实际执行的不可变快照（R1 只读）

- 全局约束与规范（摘自“接口与配置默认清单”）
  - Top-N=5，reserved_pct=0.08，flush_enabled=false（R1）；预算条状态机：OK → WARN → HARD；HARD 下禁止写操作
  - i18n：命名规范、插值校验、fallback 逻辑；可访问性与快捷键基线

## 2. 核心用户流程（CUFs）

以下流程均要求：操作完成后写入统一日志；UI 反馈采用已登记的 i18n 键；在 WARN/HARD 时按状态机门控动作。

### F1 新增黄金笔记
- 触发：用户点击“新增”
- 步骤：
  1) 打开输入区域，输入标题/正文
  2) 提交 → 调用 golden_notes.create（dry_run=false）
  3) 刷新 Top-N 列表（排序规则生效）
- 成功：显示 i18n: notes.add_success，记录日志
- 失败：预算 HARD → 禁止创建（budget.hard）；其他失败显示统一错误
- 验收：
  - 列表项数不超过 Top-N；超出有提示 golden.over.topn
  - 新增项出现在排序正确的位置；日志包含 note_id、ts

### F2 上下文注入/移除
- 触发：消息区选择消息 → 点“注入/移除”
- 步骤：调用 context.inject/remove；更新消息卡片上的“注入”标识
- 成功：显示 i18n：notes.inject_success；移除成功采用统一成功提示样式
- 失败：预算 HARD 禁止写；移除不存在时报空操作提示
- 验收：会话上下文集合与UI标识一致；日志记录变更前后 diff

### F3 GraphSync Dry-Run（生成/导出/复制）
- 触发：点击“生成 Dry-Run”
- 步骤：
  1) 调用 dry_run.generate（包含版本、会话ID、预估写入、受影响节点/关系、预算、选择、时间戳）
  2) 支持导出 JSON、复制示例
- 成功：dryrun.success / dryrun.export_success / dryrun.copy_examples
- 失败：空态提示 dryrun.empty；预算 WARN 时展示提示但不阻断；HARD 时禁止写类操作（Dry-Run本身只读允许）
- 验收：
  - 产物 JSON 通过 schema；包含必需字段；过期前多次查看状态一致
  - i18n 键存在且插值完整；S02 脚本通过

### F4 DAG 只读查看
- 触发：打开 DAG 面板
- 步骤：读取最近一次 Dry-Run 或执行快照；只读呈现
- 成功：dag.readonly.hint；执行中/失败/等待态：dag.status.in_progress / dag.status.failed / dag.status.pending
- 验收：只读状态无可交互写操作；可通过键盘浏览节点（可达性）

### F5 消息编辑/删除闭环
- 触发：在消息卡片中选择“编辑/删除”
- 步骤：
  - 编辑：message.update → 成功 msg.edit_success；失败统一错误
  - 删除：二次确认后 message.delete → 成功 msg.delete_success
- 预算：WARN 显示提示但允许；HARD 禁止写
- 验收：
  - 编辑后消息内容更新且日志包含 diff；删除后从列表移除
  - i18n 键存在；键盘可操作（Enter 确认，Esc 取消）

### F6 预算条 WARN/HARD 行为
- 触发：预算估值变化（EMA 平滑）
- 步骤：根据阈值切换状态；HARD 时禁用涉及写的按钮并显示门控提示
- 验收：
  - WARN 提示出现且不会阻断；HARD 禁止写并显示 budget.hard
  - 从 HARD 恢复到 WARN 时有引导提示（budget.released）

### F7 A/B 对比（最小可用）
- 触发：在 Dry-Run 面板选择两次结果进行对比
- 步骤：并排展示变更摘要；高亮差异（节点/关系计数、受影响集合）
- 成功：ab.compare.ready；空态：ab.compare.nochange
- 验收：仅对比只读数据；无写入；可导出差异摘要 JSON

## 3. 状态与门控（统一）
- 预算状态机：
  - OK → WARN：估值超过 warn 阈值
  - WARN → HARD：估值超过 hard 阈值
  - HARD → WARN：估值回落；需展示恢复提示
- UI 门控：
  - 写操作集合：golden.create/update/delete、message.update/delete、context.inject/remove、flush（R1禁用）
  - 在 HARD：上述按钮置灰并显示 budget.hard；日志写入失败尝试

## 4. 可访问性与快捷键
- 焦点顺序：Header → 左 → 中 → 右 → Footer；跳转锚点 Alt+1/2/3
- 组件：
  - 列表项可通过上下键导航；Enter 触发主动作，Del 触发删除二次确认
  - Dry-Run 面板：Alt+E 导出，Alt+C 复制示例
- ARIA：为只读DAG、按钮禁用、进度/状态提示补充属性

## 5. 验收口径与可测试性
- 一致性脚本：
  - S01 SpecNotes ⇄ i18n：必须通过；无缺键、无占位差异、en-US 完备
  - S02 i18n 回退与插值：必须通过；无渲染残留占位符
- 日志：所有成功/失败操作均写日志；至少含操作名、对象ID、时间戳、结果码
- i18n：所有用户可见提示均使用约定键；变量插值完整
- A/B 对比：对只读数据进行；差异摘要可导出并可解析

## 6. 追溯矩阵（摘录）
- 黄金笔记新增：F1 → API golden_notes.create → 线框《黄金笔记》→ i18n.notes.add_success → S01/S02
- Dry-Run 生成：F3 → API dry_run.generate → 线框《Dry-Run》→ i18n.dryrun.success → S01/S02
- DAG 只读：F4 → API dag.readonly → 线框《DAG只读》→ i18n.dag.readonly.hint → S01
- 预算门控：F6 → 状态机 → 线框《编辑/删除/预算条》→ i18n.budget.* → S02

## 7. 未决与后续（R1 范围内）
- A/B 对比线框与 SpecNotes：准备添加最小对比视图与键
- Dry-Run 过期窗口参数确认（默认15分钟是否合适）
- 预算阈值与 EMA 平滑系数确认

—— 文档结束 ——