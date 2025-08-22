# 自然语言工作流 DSL（最小规范）

目标：让用户用自然语言定义流程，系统编译为可执行DAG，支持审计/回放/复用。

—
## 1. 基本语法
- 结构：When / If / Do / Then / Measure
- 变量：以 $var 引用；上下文变量来自对话/证据卡/文件/图谱。
- 选择器：files(path|tag), cards(type|id), graph(path|node)
- 约束：权限/预算/副作用需静态检查；提供 Dry-run 预览。

—
## 2. 示例（A→B→C 审查链，2轮或通过阈值）
When: start_workflow name="ABC_review"
If: agents(A,B,C) and rounds<=2 or score>=threshold
Do:
  - A.write draft from files(tag="spec") using cards(type="contract")
  - B.review draft with checklist(tag="engineering") broadcast status
  - C.finalize with risk_assessment and send feedback to A
Then:
  - export report format="md" and create evidence_cards
Measure:
  - scores: coverage, conflict_rate, freshness
  - sla: total_time, token_used

—
## 3. YAML 形式示例
workflow:
  name: ABC_review
  variables:
    threshold: 0.85
    rounds: 2
  steps:
    - actor: A
      action: write
      from: files(tag: spec)
      using: cards(type: contract)
    - actor: B
      action: review
      checklist: engineering
      broadcast: status
    - actor: C
      action: finalize
      with: risk_assessment
      feedback_to: A
  outputs:
    - type: report
      format: md
    - type: evidence_cards
  measures: [coverage, conflict_rate, freshness, total_time, token_used]

—
## 4. 原子任务清单（节选）
- parse_headings, extract_terms, build_cards, vector_update, graph_write,
  detect_conflicts, suggest_refactor, render_prd, render_review,
  notify, schedule, archive, export_md/pdf/html

—
## 5. 编译与安全
- 静态检查：权限/预算/副作用/幂等；
- Dry-run：生成受影响对象、预计Token、产物清单；
- 审计：生成“工作流卡”，可回放/参数化；
- 失败与回滚：支持重试与局部回滚；敏感操作需二次确认。