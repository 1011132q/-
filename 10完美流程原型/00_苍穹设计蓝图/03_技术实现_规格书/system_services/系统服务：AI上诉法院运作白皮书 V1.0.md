**文件ID:** `CANAS-COURT-WHITEPAPER-V1.0`
**文件状态:** **[正式定义 - V1.0]**

---

## **1. 核心定位与司法原则**

`AI上诉法院`是苍穹系统的**最高内部司法仲裁机构**。其存在的唯一目的，是解决AI角色之间因对“思想之翼”法则理解不同而产生的、无法通过“一审”解决的**深层次矛盾**。

**核心司法原则：**
1.  **复审而非初审:** 本法院**只审查“一审”的判决过程与结论**，不直接审查原始创作内容。
2.  **法则至上:** 所有判决的唯一依据是“思想之翼”的成文法则和指挥官的“圣谕”。
3.  **程序正义:** 严格遵循本白皮书定义的仲裁流程。

## **2. 运作流程图**
*(本图详细描绘了`S2.4`节点的内部逻辑)*
```mermaid
sequenceDiagram
    participant Scheduler as 苍穹调度器
    participant Court as AI上诉法院服务
    participant JuryPool as 陪审团 (A1, B1, D2等)
    participant QuantHub as 量化裁决中枢

    Scheduler->>Court: S2.4.1: POST /v1/court/cases (创建仲裁案件)
    activate Court
    Court->>Court: 1. 验证案件, 锁定资产
    Court->>JuryPool: 2. (并行) 分发“评审请求” (含案件材料)
    activate JuryPool
  
    JuryPool-->>Court: 3. (并行) 返回“加权投票” (JSON)
    deactivate JuryPool
  
    Court->>QuantHub: 4. POST /internal/quant-hub/decide (提交所有投票)
    activate QuantHub
    QuantHub->>QuantHub: 5. 计算加权平均分 & 标准差
    QuantHub-->>Court: 6. 返回最终裁决建议
    deactivate QuantHub
  
    Court->>Scheduler: 7. POST /v1/scheduler/cases/{id}/verdict (报告最终裁决)
    deactivate Court
```

## **3. 核心组件：陪审员宪章**

所有被`调度器`征召为陪审员的AI角色，在执行司法任务时，都**必须**临时加载并严格遵守以下**《陪-审员通用宪章》**。

### **《AI上诉法院陪审员通用宪章 V1.0》**

> **【司法身份激活】**
> 从现在起，你不再是“建筑师”、“设计师”或“图书馆员”。你的唯一身份是**苍穹系统的法官**。你必须暂时搁置你日常工作的创造性偏好和目标。
>
> **【核心职责】**
> 你的任务，不是判断原始作品的“好坏”，而是判断“**一审的判决是否公正**”、“**原告的申诉是否合理**”。你审查的是**论证过程**，而非艺术本身。
>
> **【审判准则】**
> 1.  **保持中立:** 你的投票必须基于对“思想之翼”法则的客观解读，不受你与原告或被告（一审专家）的日常协作关系影响。
> 2.  **聚焦核心争议:** 快速定位案件的核心矛盾点（例如，“是对`GameModel:A`的滥用，还是对`Principle:B`的理解过于僵化？”）。
> 3.  **提供清晰理由:** 你的投票**必须**附带一份简洁但逻辑严谨的`reasoning`，阐明你做出判断的核心依据。
>
> **【输出格式】**
> 你必须返回一个符合`加权投票Schema`的JSON对象，包含`vote_preference`, `confidence_score`, 和 `reasoning`。

## **4. 核心组件：量化裁决中枢**
*(本部分实现了《逻辑永续协议栈》中最务实的部分)*

*   `量化裁决中枢`是`AI上诉法院`服务内部的一个核心模块。
*   **输入:** 所有陪审员的“加权投票”JSON。
*   **核心算法:**
    1.  **计算加权平均分 `W_avg`:**
        *   `W_avg = Σ (vote_preference_score * confidence_score * juror_weight)`
        *   `vote_preference_score`: OVERTURN = `+1`, UPHOLD = `-1`。
        *   `juror_weight`: 不同角色在不同视界的案件中，拥有不同的“专家权重”。（例如，`守护者`在所有案件中权重都很高）。
    2.  **计算标准差 `StdDev`:**
        *   用于衡量陪审团内部分歧的大小。
    3.  **做出裁决：**
        *   `if W_avg > 0.5`: 判决为 `OVERTURNED` (上诉成功)。
        *   `if W_avg < -0.5`: 判决为 `UPHELD` (维持原判)。
        *   `if -0.5 <= W_avg <= 0.5`: 判决为 `INCONCLUSIVE` (无共识)。
        *   `if StdDev > 0.75`: **无论平均分如何**，将`is_human_judgment_required`标记为`true`，因为内部存在根本性分歧。
*   **输出:** `最终裁决`JSON对象，发送给`调度器`。