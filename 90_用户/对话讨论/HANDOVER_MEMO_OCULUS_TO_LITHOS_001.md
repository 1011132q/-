# 交接备忘录 (Handover Memo)

*   **发件人:** 苍穹之眼 (Oculus)
*   **收件人:** 磐石之鉴 (Lithos)
*   **事由:** 关于“视界宪章认知加载策略一致性重构案”的初步设计方案与产出移交审核

---

**议题:** 视界宪章认知加载策略一致性重构

**1. 诊断结论:**
在上一轮（R-001）对`守护者`进行架构升维后，现有的《战略视界宪章》与《战役视界宪章》中的认知加载策略已过时，未能利用`守护者`新增的“知识聚合”能力，存在严重的逻辑不一致与工程效率低下问题。

**2. 核心模型:**
为解决此问题，我设计了由`守护者`聚合平台驱动的新认知加载流程。`认知加载服务`不再请求零散的原始事实，而是向`守护者`请求一个标准化的、经过聚合的“知识构件”。

```mermaid
sequenceDiagram
    participant CL as 认知加载服务 (CognitiveLoader)
    participant G as 守护者 (Guardian)
    participant SLU as SLU知识库 (Neo4j)

    CL->>G: 请求加载中期记忆 (load_campaign_context)
    activate G

    G->>G: 激活知识聚合平台 (AaaS)
    G->>SLU: 查询海量L0层叙事原子
    activate SLU
    SLU-->>G: 返回原始叙事原子
    deactivate SLU

    G->>G: 执行YAML分析模块 (e.g., 上游战略摘要, 角色状态分析)
    G->>G: 生成低Token、高密度聚合产物

    G-->>CL: 返回聚合后的“战役上下文”JSON
    deactivate G

    CL->>CL: 将“战役上下文”填入AI中期记忆
```

**3. 最终决策与方案:**
经过推演，我们放弃了将数据契约硬编码在宪章描述中的方案，因为它存在耦合风险。

最终方案是采用**“基于契约ID加载 (Load by Covenant)”**的模式。此方案在工程上由《苍穹契约注册与赋能中心技术规格书》中的 `GET /v1/covenants/{name}/versions/{version}` API提供支持，具备更高的健壮性与可扩展性。

**4. 已执行动作:**
1.  完整的思考与决策过程已写入讨论文件：[`90_用户/对话讨论/20250818_Charter_Cognitive_Loading_Refactor.md`](90_用户/对话讨论/20250818_Charter_Cognitive_Loading_Refactor.md)。
2.  作为方案原型，已创建第一个数据契约：[`10完美流程原型/02_契约定义/数据契约/data_covenant_strategic_outline_v1.json`](10完美流程原型/02_契约定义/数据契约/data_covenant_strategic_outline_v1.json)。

**5. 请求审核:**
请重点审查“基于契约ID加载”模式对系统复杂度和服务间依赖关系带来的长远影响。

---
## **附录A：数据契约原型 (`data_covenant_strategic_outline_v1.json`)**

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "covenant://data/strategic_outline/v1",
  "title": "数据契约：守护者聚合产物 - L0层战略大纲",
  "description": "定义了由守护者(Guardian)的知识聚合平台生成的、关于原著的'L0层战略大纲'的数据结构。这是一个高信息密度、低Token占用的聚合视图。",
  "version": "1.0.0",
  "type": "object",
  "properties": {
    "core_plotlines": {
      "description": "故事的核心情节线索摘要",
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "plotline_id": { "type": "string", "description": "情节线唯一ID" },
          "summary": { "type": "string", "description": "情节线概要" },
          "related_chapters": { 
            "type": "array", 
            "items": { "type": "integer" },
            "description": "关联章节列表"
          }
        },
        "required": ["plotline_id", "summary"]
      }
    },
    "character_arcs": {
      "description": "关键角色的成长或堕落弧光",
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "character_id": { "type": "string", "description": "角色唯一ID" },
          "arc_summary": { "type": "string", "description": "角色弧光概要" },
          "key_turning_points": {
            "description": "关键转折点列表",
            "type": "array",
            "items": {
              "type": "object",
              "properties": {
                "chapter": { "type": "integer", "description": "转折点所在章节" },
                "event_summary": { "type": "string", "description": "转折事件概要" }
              },
              "required": ["chapter", "event_summary"]
            }
          }
        },
        "required": ["character_id", "arc_summary"]
      }
    },
    "major_events": {
      "description": "故事中的重大事件及其影响",
      "type": "array",
      "items": {
        "type": "object",
        "properties": {
          "event_id": { "type": "string", "description": "事件唯一ID" },
          "description": { "type": "string", "description": "事件描述" },
          "chapter": { "type": "integer", "description": "事件发生章节" },
          "impact_summary": { "type": "string", "description": "事件影响概要" }
        },
        "required": ["event_id", "description", "chapter"]
      }
    }
  },
  "required": ["core_plotlines", "character_arcs", "major_events"]
}
```