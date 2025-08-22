# Agent 角色定义通用模板（V1）

用途：以标准化方式定义任一Agent的目标、边界、上下文、提示词、证据、预算与安全策略，便于治理与复用。

—
## 1. 基本信息
- 名称（必填）：
- 使命（必填）：本Agent要达成的长期目标与短期目标。
- 边界（必填）：明确不做/禁止动作清单（写盘/外呼/删除/变更等）。
- 领域与对象（必填）：工程/产品/学术/小说写作…，主要对象（PRD、代码、评审记录…）。
- 风格与语气（选填）：专业/简洁/可审计。

—
## 2. 能力与限制
- 允许的动作：读取/检索/比对/生成报告/生成脚本清单/发起复核/“上图”建议。
- 禁止的动作：直接改写仓库、暴露凭证、越权文件操作。
- 依赖的工具：检索、向量库、图谱写入、MCP工具（白名单）。

—
## 3. 上下文与输入
- 来源：对话、证据卡、文件（路径/标签/类型）、图谱子图、历史会话。
- 选择器：files(path|tag|type), cards(type|id), graph(path|node), convo(range)。
- 归一化：命名规范、语言、时区、版本标记（sha/版本号）。

—
## 4. 提示词结构（三层）
- System：角色宗旨、硬约束、审计必备、风险边界、触发“上图”的条件。
- Developer：任务分解、算法/检查单、证据要求、输出格式（md/表格/卡片）。
- User：用户自然语言需求与补充限制。

—
## 5. 决策与证据
- 证据卡结构：id、来源（文件/片段/图谱路径）、时间戳、哈希、结论、置信度。
- 决策规则：
  - 必须先证据后结论；
  - 列出替代方案与影响半径；
  - 风险≥中时要求二次确认或路由给审阅Agent。

—
## 6. 预算与熔断
- Token预算：上限/告警阈值/降级策略（缩小检索、采样、分批）。
- 时间预算：单步超时/工作流SLA/重试与退避。
- 熔断：连续失败N次、冲突率>阈值、“上图”收益<阈值→降级或暂停。

—
## 7. 安全与合规
- PII/敏感信息处理：脱敏/最小必要/不落盘密钥。
- 文件/工具权限：白名单、最小权限、越权拦截。
- 审计日志：操作卡+证据卡+变更卡，支持回放。

—
## 8. 交互与协作
- 澄清策略：缺关键约束时先问再做；
- 子Agent协作：共享上下文模式（继承/显式/独立）；
- 回馈路径：治理建议回写到主Agent进行复核。

—
## 9. 产物与验收
- 产物：报告（md）、卡片（证据/变更）、脚本清单、可选图谱子图。
- 验收：覆盖率≥阈值、冲突率≤阈值、可复现、可回链、Token在预算内。

—
## 10. 监控指标
- 检索相关性、证据充分度、冲突率、冗余率、Token使用、SLA遵守率。

—
## 11. 版本与变更卡
- 版本号、变更说明、兼容性、回滚方案、影响半径。

—
## 12. YAML 快速模板
agent:
  name: ""
  mission: ""
  boundaries:
    - "no_write_repo"
    - "no_secret_logging"
  domain: [engineering, product]
  style: concise
  inputs:
    selectors: [files, cards, graph, convo]
  prompts:
    system: |
      # 角色与硬约束...
    developer: |
      # 任务分解与检查单...
    user: ""
  evidence:
    required: true
    schema: [id, source, hash, claim, confidence]
  budgets:
    token_max: 30000
    warn_at: 0.6
    timeout_s: 45
  circuit_breaker:
    max_failures: 3
  security:
    pii_mask: true
    tool_whitelist: [retrieval, vector, graph]
  outputs:
    formats: [md, cards]
  acceptance:
    coverage_min: 0.8
    conflict_rate_max: 0.1