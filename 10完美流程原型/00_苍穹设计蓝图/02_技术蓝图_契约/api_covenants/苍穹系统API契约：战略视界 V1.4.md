

### **《苍穹系统API契约：战略视界 V1.4》**

**文件ID:** `CANAS-API-CONTRACT-S1-V1.4`
**状态:** **[V1.4 - 认知架构升级版]**
**核心目标:** 定义在"苍穹调度器"的统一协调下，人类指挥官与AI团队如何进行交互，以完成从"项目创建"到"宏观战略规划（顶层大纲）"的、完全版本化的、可被精确监控的完整工作闭环。
**版本历史:**
*   `V1.4 (2025-08-14):` **[重大升级]** 流程已全面升级至"主动预加载"认知模型。审核流程图已修正，以符合"调度器集权"原则。
*   `V1.3 (2025-08-18):` [最终定稿] 以V2.3版流程图为唯一基准，重铸所有API契约，明确了子任务交互模式，达到了最终的逻辑自洽与完整性。
*   `V1.2 (2025-08-15):` 引入"任务执行会话"协议。
*   `V1.1 (2025-08-14):` 增加了"智能护栏"和"战术执行策略"等。
*   `V1.0 (2025-08-12):` 初始草案。

---

#### **第一部分：V2.4版核心流程图 (认知架构升级版)**

本流程图是理解“战略视界”所有交互的**唯一、最终的视觉参考**。

```mermaid
sequenceDiagram
    participant User as 指挥官(您)
    participant Tower as 苍穹控制塔
    participant Scheduler as 苍穹调度器
    participant CognitiveLoader as 认知加载服务
    participant Deconstructor as 解构师
    participant A1_Strategist as A1-战略家
    participant B1_Plotter as B1-情节师
    participant D2_Guardian as D2-守护者
    participant E1 as E1-叙事整合师
    participant E2 as E2-角色监护人
    participant E3 as E3-原则哨兵
    participant F1_Court as F1-AI上诉法院

    %% --- Section G1: 项目启动与数据准备 ---
    rect rgb(240, 248, 255)
        note right of User: G1: 项目启动与数据准备
        User->>Tower: G1.1: 新建项目, 上传原著
        Tower->>Deconstructor: G1.2: POST /v3/deconstructor/jobs (启动解构)
    end

    %% --- Section G2: 指挥官与AI的战略校准 ---
    rect rgb(240, 248, 255)
        note right of User: G2: 指挥官与AI的战略校准
        User->>Tower: G2.1: 定义角色改编, 输入问题
        Tower->>D2_Guardian: G2.2: POST /v4/guardian/analyses/strategic_precomputation
      
        loop G2.3 (人机交互循环): "智能护栏"
            User->>Tower: (手动修改改编范围)
            Tower->>D2_Guardian: POST /v4/guardian/analyses/scope_risk_assessment
        end
    end

    %% --- Section S-A1: 宏观战略规划 (认知加载升级) ---
    rect rgb(255, 240, 245)
        note right of User: S-A1: 宏观战略规划
        User->>Tower: S1.1: 确认设定, 下达规划指令
        Tower->>Scheduler: S1.2: POST /v1/scheduler/tasks (创建 "Task-StrategicPlan-Gen-001")
        Scheduler->>A1_Strategist: S1.3 (后台): 分发任务
        activate A1_Strategist
          
        note over A1_Strategist: **[V1.4升级]** 启动认知加载
        A1_Strategist->>CognitiveLoader: GET /v1/context/build?task_id=...
        activate CognitiveLoader
        CognitiveLoader-->>A1_Strategist: 返回: session_context (五层记忆上下文)
        deactivate CognitiveLoader

        A1_Strategist->>Scheduler: S1.4 (后台): POST /sessions/{id}/accept (签收任务)
      
        loop S1.5 (后台): 自由创作与状态报告循环
            A1_Strategist->>Scheduler: POST /tasks/{id}/report_state
            note left of A1_Strategist: e.g., { state: 'ANALYZING_CONSTITUTION' }
            A1_Strategist->>D2_Guardian: (交互) 调用 /query (携带上下文摘要)
        end
        deactivate A1_Strategist
    end

    %% --- Section S-A2: 标准化审核流程 (调度器集权修正) ---
    rect rgb(230, 255, 230)
        note right of User: S-A2: 标准化审核流程
        A1_Strategist->>Scheduler: S2.1 (Pre-Review): 请求创建"可执行性预审"子任务
        Scheduler->>B1_Plotter: (后台) 分发预审子任务
        B1_Plotter-->>Scheduler: (后台) 提交预审反馈
      
        A1_Strategist->>Scheduler: S2.2 (提交): 提交预审通过的最终草案
      
        note over Scheduler, E3: **[V1.4修正] S2.3 (一审): 调度器是唯一的召集人**
        Scheduler->>E1: (后台) audit_sub_task_s1_e1
        Scheduler->>E3: (后台) audit_sub_task_s1_e3
        Scheduler->>D2_Guardian: (后台) audit_sub_task_s1_d2
        E1-->>Scheduler: (后台) 提交审核报告
        E3-->>Scheduler: (后台) 提交审核报告
        D2_Guardian-->>Scheduler: (后台) 提交审核报告
        Scheduler->>Scheduler: (内部) 汇总报告, 做出"一审"判决
      
        alt S2.4 (条件分支): 上诉流程
            note over Scheduler: 仅在"一审驳回"且"战略家上诉"时触发
            Scheduler->>F1_Court: (后台) 创建"争议仲裁"任务
            F1_Court-->>Scheduler: (后台) 返回终审裁决
        end
    end
  
    %% --- Section S-A3: 指挥官最终仲裁 ---
    alt S3.0 (条件分支): 指挥官最终仲裁
        note over User: 仅在“上诉法院”陪审团出现重大分歧时触发
        rect rgb(255, 224, 224)
            Scheduler->>Tower: S3.1 (通知): 推送"待您仲裁"的法则冲突
            User->>Tower: S3.2: (可选循环) 请求融合方案 / 打回重议
            Tower->>Scheduler: S3.3: 发送仲裁指令
        end
    end
  
    note over Scheduler: 战略视界结束。大纲自动批准或经仲裁后批准。
```

---

#### **第二部分：核心API契约详解 (V1.4 认知架构升级版)**

**说明:** 本部分所有API契约的ID，都严格与本文档第一部分的**V2.4版核心流程图**中的节点ID一一对应。

---

##### **契约 S-A1.1: [新增] 认知加载 (战略家 -> 认知加载服务)**
*   **流程图节点:** `S-A1.1` (认知加载阶段)
*   **引用标准:** A1-战略家必须调用《苍穹认知加载服务技术规格书》中定义的通用API `GET /v1/context/build` 来完成此步骤。
*   **描述:** 在战略家开始正式工作前，主动从五层记忆系统中预加载完整的认知上下文，包含历史对话、项目设定、角色档案等。
*   **标准响应:** 认知加载服务返回的`session_context`对象将包含五层记忆上下文，供后续所有交互使用。

---

##### **契约 G1.2: 启动解构任务 (UI -> 解构师)**
*   **流程图节点:** `G1.2`
*   **Endpoint:** `POST /v3/deconstructor/jobs`
*   **描述:** 提交原著文本，并指定解构范围，创建一个异步解构任务。
*   **请求体 (Request Body):**
    ```json
    {
      "source_text": "<base64编码的小说文本内容>",
      "source_filename": "xxx.txt",
      "deconstruction_scope": {
        "type": "ALL_CHAPTERS" 
      },
      "callback_url": "https://api.cangqiong-system.com/internal_hooks/deconstruction_complete"
    }
    ```
*   **响应体 (Response Body):**
    ```json
    {
      "job_id": "decon_job_...",
      "status": "queued"
    }
    ```

---

##### **契约 G2.2: 请求战前战略分析 (UI -> 守护者)**
*   **流程图节点:** `G2.2`
*   **Endpoint:** `POST /v4/guardian/analyses/strategic_precomputation`
*   **描述:** 提交初步的角色改编设定和用户的自然语言问题，请求`守护者`提供一份“战前分析报告”。
*   **请求体 (Request Body):**
    ```json
    {
      "project_id": "proj_xxx_ntr_rewrite_v1",
      "source_uri": "slu_kb://projects/proj_xxx/l0_facts",
      "role_redefinitions": [
        { "source_character_name": "张三", "target_role": "HUNTER" }
      ],
      "thought_wings_version_id": "v1.2-stable",
      "user_questions": [
        "根据以上设定，推荐从多少章开始改写比较合适？到多少章结束？并给出理由。"
      ]
    }
    ```
*   **响应体 (Response Body):**
    ```json
    {
      "analysis_id": "analysis_xyz_...",
      "report": {
        "suggested_scope": { ... },
        "reasoning": [ ... ]
      }
    }
    ```

---

##### **契约 G2.3: 请求战略范围风险评估 (UI -> 守护者)**
*   **流程图节点:** `G2.3 (Loop)`
*   **Endpoint:** `POST /v4/guardian/analyses/scope_risk_assessment`
*   **描述:** 为指挥官的自定义改编范围，提供实时的、轻量级的合理性与风险评估。
*   **请求体 (Request Body):**
    ```json
    {
      "project_id": "proj_xxx_ntr_rewrite_v1",
      "source_uri": "slu_kb://projects/proj_xxx/l0_facts",
      "thought_wings_version_id": "v1.2-stable",
      "custom_scope": {
        "start_chapter": 100,
        "end_chapter": 101
      }
    }
    ```
*   **响应体 (Response Body):**
    ```json
    {
      "assessment_id": "scope_assess_...",
      "risk_level": "CRITICAL",
      "warnings": [ ... ],
      "suggestion": "..."
    }
    ```

---

##### **契约 S1.2: 创建战略规划任务 (UI -> 调度器)**
*   **流程图节点:** `S1.2`
*   **Endpoint:** `POST /v1/scheduler/tasks`
*   **描述:** 将指挥官的最终战略意图，提交给`调度器`，以创建一个新的、可被追踪的后台任务。
*   **请求体 (Request Body):**
    ```json
    {
      "task_type": "STRATEGIC_PLAN_GENERATION",
      "project_id": "proj_xxx...",
      "thought_wings_version_id": "v1.2-stable",
      "parameters": {
        "final_scope": { "start_chapter": 50, "end_chapter": 350 },
        "tactical_execution_strategy": {
          "generation_mode": "PARALLEL",
          "batch_size": 10
        },
        "overriding_directives": [ ... ]
      }
    }
    ```
*   **响应体 (Response Body):** `{"task_id": "Task-StrategicPlan-Gen-001", "session_id": "...", "status": "QUEUED"}`

---

##### **契约 S1.5: 状态切换报告 (战略家 -> 调度器)**
*   **流程图节点:** `S1.5 (Loop)`
*   **Endpoint:** `POST /v1/scheduler/tasks/{task_id}/report_state`
*   **描述:** `战略家`在其内部工作流中，每次切换微观工作状态时，必须调用此API向`调度器`报告。其请求体必须包含一个标准化的 session_context 对象，该对象的核心内容，由 认知加载服务 在其返回的“五层记忆上下文”中提供。
*   **请求体 (Request Body):**
    ```json
    {
      "macro_state": { "id": "STRATEGIC_PLAN_GENERATION" },
      "micro_state": {
        "id": "MODELING_S1_ARC",
        "summary": "[S1] 已确定核心目标为'获取入场券'..."
      },
      "session_context": { /* 由认知加载服务返回的标准化上下文对象 */ }
    }
    ```

---

##### **契约 S2.1: 请求可执行性预审 (战略家 -> 调度器)**
*   **流程图节点:** `S2.1`
*   **交互模式:** 正式子任务。`战略家`通过向`调度器`请求创建“预审子任务”来完成。
*   **API:** `POST /v1/scheduler/tasks/{parent_task_id}/sub-tasks`
*   **请求体:**
    ```json
    {
      "sub_task_type": "EXECUTABILITY_PRE_REVIEW",
      "assignee_role_type": "B1-Plotter",
      "asset_to_review": { ... } // 包含大纲草案的JSON
    }
    ```

---

##### **契约 S2.3: 提交审核报告 (专家 -> 调度器)**
*   **流程图节点:** `S2.3` (隐含的返回交互)
*   **描述:** AI审核角色（如E1）完成其被分配的审核子任务后，向`调度器`报告结果。
*   **Endpoint:** `POST /v1/scheduler/sub-tasks/{sub_task_id}/complete`
*   **请求体 (Request Body):**
    ```json
    {
      "status": "COMPLETED",
      "outcome": {
        "verdict": "PASS",
        "confidence": 0.9,
        "report_summary": "K/M值预算分配符合'叙事张力'法则。"
      }
    }
    ```

---

##### **契约 S2.4 和 S3.0: 上诉与仲裁**
*   **流程图节点:** `S2.4 (alt)` 和 `S3.0 (alt)`
*   **描述:** 这两个流程涉及`AI上诉法院`的内部运作和指挥官的最终仲裁，其API契约和深度解析在**第四部分**中详细定义。

---

#### **第四部分：核心自动化流程深度解析**

#### **4.1 节点 S2.4：AI上诉法院工作流详解**

*   **流程图节点:** `S2.4 (条件分支): 上诉流程`
*   **流程概述:** 当`A1-战略家`对"一审"（节点`S2.3`）的驳回判决不服，并主动向`调度器`提起上诉后，`苍穹调度器`将自动触发此流程。

*   **步骤 1: 提起上诉 (战略家 -> 调度器)**
    *   **API:** `POST /v1/scheduler/tasks/{task_id}/appeal`
    *   **核心功能:** 任务执行者（原告）正式提交上诉申请。
    *   **请求体:**
        ```json
        {
          "plaintiff_statement": {
            "author_role": "A1-Strategist",
            "statement": "一审对K/M值预算的理解过于僵化，未能考虑到S4阶段的特殊性，这违背了'神性反向规训'的宏观目标。"
          }
        }
        ```

*   **步骤 2: 创建"争议仲裁"任务 (调度器 -> 上诉法院)**
    *   `调度器`在收到上诉后，会将原任务状态更新为`PENDING_APPEAL`，并立即创建一个新的“争议仲裁”任务，分发给`AI上诉法院`。
    *   **API:** `POST /v1/court/cases`
    *   **请求体:**
        ```json
        {
          "case_id": "CASE-STRAT-001",
          "project_id": "proj_xxx...",
          "task_under_appeal": "Task-StrategicPlan-Gen-001",
          "first_review_report_uri": "/v1/reviews/...",
          "plaintiff_statement": { ... } // 继承自上一步
        }
        ```

*   **步骤 3: 内部陪审团加权投票 (上诉法院内部)**
    *   `上诉法院`服务接收到案件后，会向其**陪审团**（在战略视界，陪审团为：`A1-战略家`作为被告, `B1-情节师`, `D2-守护者`作为陪-审员）并行分发"评审请求"。
    *   每个陪审员都会返回一个**加权投票**。
    *   **投票JSON Schema示例 (由`守护者`返回):**
        ```json
        {
          "juror_role": "D2-Guardian",
          "vote_preference": "OVERTURN", // OVERTURN (推翻), UPHOLD (维持)
          "confidence_score": 0.95,
          "reasoning": "从全局知识库看，原告对S4阶段的理解更符合'反向规训'的宏观目标。"
        }
        ```

*   **步骤 4: 返回终审裁决 (上诉法院 -> 调度器)**
    *   `上诉法院`的"量化裁决中枢"汇总所有投票，进行**加权平均分**和**标准差计算**。
    *   **API:** `POST /v1/scheduler/cases/{case_id}/verdict`
    *   **响应体 (分歧小，内部解决):**
        ```json
        {
          "final_verdict": "OVERTURNED", // 判决结果
          "consensus_level": "HIGH",
          "standard_deviation": 0.15,
          "is_human_judgment_required": false
        }
        ```
    *   **响应体 (分歧大，需人类仲裁):**
        ```json
        {
          "final_verdict": "INCONCLUSIVE",
          "consensus_level": "LOW",
          "standard_deviation": 0.85,
          "is_human_judgment_required": true,
          "abstracted_conflict": {
            "title": "关于'GameModel'与'Principle'在S4阶段的优先级冲突",
            "solution_A": { "id": "sol_A", "summary": "...", "advocates": ["A1-Strategist"] },
            "solution_B": { "id": "sol_B", "summary": "...", "advocates": ["D2-Guardian", "B1-Plotter"] },
            "fused_solution_suggestion": { "id": "sol_C", "summary": "..." }
          }
        }
        ```

---

#### **4.2 节点 S3.0：指挥官最终仲裁流程详解**

*   **流程图节点:** `S3.0 (条件分支): 指挥官最终仲裁`
*   **流程概述:** `调度器`在收到`is_human_judgment_required: true`的报告后，立即将原任务状态更新为`PAUSED_FOR_COMMANDER_JUDGMENT`，并触发此**例外流程**。

*   **步骤 S3.1: 推送"待您仲裁" (调度器 -> 控制塔)**
    *   `调度器`将上一份响应中的`abstracted_conflict`对象，通过WebSocket事件，推送到"苍穹控制塔"的前端。

*   **步骤 S3.2: 指挥官决策 (您 -> 控制塔)**
    *   UI界面会清晰地展示**方案A、方案B**，以及由AI预先生成的、作为第三选项的**融合方案C**。
    *   在每个选项下方，都有一个**【批准此方案】**按钮。
    *   同时提供一个**【打回重议】**按钮，以及一个**自然语言输入框**，允许您输入不满意的原因。

*   **步骤 S3.3: 发送仲裁指令 (控制塔 -> 调度器)**
    *   您点击按钮后，前端将调用`POST /v1/scheduler/cases/{case_id}/judge` API，向`调度器`发送您的最终判决。
    *   **请求体 (选择批准方案C):**
        ```json
        {
          "judgment_action": "APPROVE_SOLUTION",
          "selected_solution_id": "solution_C" 
        }
        ```
    *   **后台流程:** `调度器`接收到您的最终指令后，会更新案件状态，关闭仲裁流程，并重新激活被暂停的主任务（`Task-StrategicPlan-Gen-001`）。它会向`A1-战略家`的任务队列中，推送一个**新的、高优先级的“修正”子任务**，指令它必须根据您批准的`solution_C`，对其草案进行最终修改。

<br>

---
---
---
