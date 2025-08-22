
---

### **《苍穹系统API契约：战役视界 V1.4》- 认知架构升级与审核流程修正版**

**文件ID:** `CANAS-API-CONTRACT-S2-V1.4`
**状态:** **[V1.4 - 认知架构升级与审核流程修正版]**

---

#### **第一部分：V2.4版核心流程图 (认知架构升级版)**
*(此部分为V1.4升级后的认知架构版本，包含认知加载阶段和调度器集权修正)*
```mermaid
sequenceDiagram
    participant User as 指挥官(您)
    participant Tower as 苍穹控制塔
    participant Scheduler as 苍穹调度器
    participant CognitiveLoader as 认知加载服务
    participant B1_Plotter as B1-情节师
    participant C1_Workshop as C1-创作工作坊
    participant D2_Guardian as D2-守护者
    participant E1 as E1-叙事整合师
    participant E2 as E2-角色监护人
    participant E3 as E3-原则哨兵
    participant F1_Court as F1-AI上诉法院

    %% --- Section C-A1: 战役启动与规划 (认知加载升级) ---
    rect rgb(240, 248, 255)
        note right of Scheduler: C-A1: 战役启动与规划
        Scheduler->>B1_Plotter: C1.1 (后台): 分发 "Task-ArcGen-S1"
        activate B1_Plotter
        
        note over B1_Plotter: **[V1.4升级]** 启动认知加载
        B1_Plotter->>CognitiveLoader: GET /v1/context/build?task_id=...
        activate CognitiveLoader
        CognitiveLoader-->>B1_Plotter: 返回: session_context (五层记忆上下文)
        deactivate CognitiveLoader
        
        B1_Plotter->>Scheduler: C1.2 (后台): 签收任务
        loop C1.3 (后台): 自由创作与状态报告循环
            B1_Plotter->>Scheduler: C1.3.1: 报告新状态
            B1_Plotter->>D2_Guardian: C1.3.3: 自由交互(携带上下文摘要)
        end
        deactivate B1_Plotter
    end

    %% --- Section C-A2: 标准化审核流程 (调度器集权修正) ---
    rect rgb(230, 255, 230)
        note right of Scheduler: C-A2: 标准化审核流程
        B1_Plotter->>Scheduler: C2.1 (Pre-Review): 请求创建“可执行性预审”子任务
        Scheduler->>C1_Workshop: (后台) 分发预审子任务
        C1_Workshop-->>Scheduler: (后台) 提交预审反馈
   
        B1_Plotter->>Scheduler: C2.2 (提交): 提交预审通过的最终草案
   
        note over Scheduler, E3: **[V1.4修正] C2.3 (一审): 调度器是唯一的召集人**
        Scheduler->>E1: (后台) audit_sub_task_c1_e1
        Scheduler->>E2: (后台) audit_sub_task_c1_e2
        Scheduler->>E3: (后台) audit_sub_task_c1_e3
        Scheduler->>D2_Guardian: (后台) audit_sub_task_c1_d2
        E1-->>Scheduler: (后台) 提交审核报告
        E2-->>Scheduler: (后台) 提交审核报告
        E3-->>Scheduler: (后台) 提交审核报告
        D2_Guardian-->>Scheduler: (后台) 提交审核报告
        Scheduler->>Scheduler: (内部) 汇总报告, 做出"一审"判决
   
        alt C2.4 (条件分支): 上诉流程
            Scheduler->>F1_Court: (后台) 创建“争议仲裁”任务
            F1_Court-->>Scheduler: (后台) 返回终审裁决
        end
    end

    %% --- Section C-A3: 批次生成与指挥官审核 ---
    rect rgb(255, 240, 245)
        note right of Scheduler: C-A3: 批次生成与指挥官审核
        Scheduler->>C1_Workshop: C3.1 (后台): 分发第一批“章节撰写”任务
        C1_Workshop->>Scheduler: C3.2 (后台): 报告批次任务全部完成
        Scheduler->>Tower: C3.3 (通知): 推送"待您审核"的批次
        loop C3.4 (可选循环): 指휘官反馈与重写
            User->>Tower: 输入反馈, (可选)指定重写范围
            Tower->>Scheduler: 发送审核指令
        end
    end
```

---

#### **第二部分：核心API契约详解 (V1.4 认知架构升级版)**

**说明:** 本部分所有API契约的ID，都严格与本文档第一部分的**V2.4版核心流程图**中的节点ID一一对应。

---

##### **契约 C1.1: 创建章纲生成任务 (调度器 -> 情节师)**
*   **流程图节点:** `C1.1`
*   **交互模式:** 任务队列。`调度器`将一个包含`task_id`, `session_id`和上游`strategic_plan`依赖的任务，推送到`情节师`的专属任务队列中。
*   **任务体 (Task Payload) Schema:**
    ```json
    {
      "task_id": "task_arc_gen_s1_001",
      "session_id": "session_arc_gen_s1_...",
      "task_type": "CAMPAIGN_ARC_GENERATION",
      "reporting_interval_seconds": 300,
      "input_dependencies": {
        "strategic_plan": {
          "id": "plan_abc_123",
          "version": "1.0",
          "uri": "/v4/guardian/strategic-plans/plan_abc_123"
        }
      },
      "target": { 
        "narrative_stage_to_plan": "S1"
      }
    }
    ```

##### **契约 C1.1.1: [新增] 认知加载 (情节师 -> 认知加载服务)**
*   **流程图节点:** `C1.1.1`
*   **引用标准:** 严格遵循《苍穹认知加载服务技术规格书》中的通用API `GET /v1/context/build`
*   **描述:** 当`B1-情节师`收到`C1.1`的任务后，必须立即调用此通用API，获取包含五层记忆模型的完整上下文。该上下文将为其后续的所有创作决策提供认知基础。
*   **Endpoint:** `GET /v1/context/build`
*   **请求参数 (Query Parameters):**
    *   `task_id` (string, required): 来自`C1.1`任务体的`task_id`
    *   `project_id` (string, required): 当前项目的全局ID
    *   `memory_layers` (string, optional): 指定需要加载的记忆层，默认为"all"
*   **标准响应体 (Response Body):**
    ```json
    {
      "session_context": {
        "version": "ctx_s2_arc_gen_001_v1",
        "absolute_memory": { ... },
        "persona_memory": { ... },
        "long_term_memory": { ... },
        "mid_term_memory": { ... }
        // 注意：短期记忆(守护者推荐)不在此处构建
      },
      "metadata": {
        "loaded_at": "2024-12-19T10:30:00Z",
        "memory_version": "v2.1"
      }
    }
    ```

---

##### **契约 C1.2: 任务签收 (情节师 -> 调度器)**
*   **流程图节点:** `C1.2`
*   **Endpoint:** `POST /v1/scheduler/sessions/{session_id}/accept`
*   **核心功能:** `情节师`在开始处理任务前，必须调用此接口向`调度器`"签收"，`调度器`据此将会话状态更新为`RUNNING`。

##### **契约 C1.3: 自由创作与状态报告 (循环)**
*   **流程图节点:** `C1.3`
*   **C1.3.1 - 状态切换报告 (情节师 -> 调度器):**
    *   **Endpoint:** `POST /v1/scheduler/tasks/{task_id}/report_state`
    *   **核心功能:** `情节师`每次切换内部工作状态时，必须调用此API向`调度器`报告。
    *   **后台联动:** `调度器`收到报告后，会异步将此状态信息"抄送"给`守护者`。
*   **C1.3.2 - 上下文同步 (调度器 -> 守护者):**
    *   **Endpoint:** `POST /v4/guardian/internal/sync_context`
    *   **核心功能:** `守护者`接收来自`调度器`的状态抄送，更新其短期记忆。
*   **C1.3.3 - 智慧交互 (情节师 -> 守护者):**
    *   **Endpoint:** `POST /v4/guardian/recommend_action` (及其他查询API)
    *   **核心功能:** `情节师`可任意多次调用`守护者`的API获取灵感和信息。
    *   **请求体必须包含** `session_context` 对象，该对象的核心内容，由**认知加载服务**在其返回的"五层记忆上下文"中提供，必须严格保持其标准格式。

##### **契约 C2.1: 请求可执行性预审 (情节师 -> 调度器) [核心修正]**
*   **流程图节点:** `C2.1`
*   **交互模式:** **正式子任务**，严格对齐《战略视界》的实现。
*   **API:** `情节师`调用`POST /v1/scheduler/tasks/{parent_task_id}/sub-tasks`
*   **核心功能:** `情节师`请求`调度器`创建一个“可执行性预审”子任务，并分发给`创作工作坊`。
*   **请求体:**
    ```json
    {
      "sub_task_type": "EXECUTABILITY_PRE_REVIEW_ARC",
      "assignee_role_type": "C1-Workshop",
      "asset_to_review": { ... } // 包含章纲草案的JSON
    }
    ```

##### **契约 C2.2: 提交最终草案 (情节师 -> 调度器)**
*   **流程图节点:** `C2.2`
*   **Endpoint:** `POST /v1/scheduler/tasks/{task_id}/report_state`
*   **核心功能:** `情节师`在预审通过后，调用此API，将状态切换为`PENDING_REVIEW`，并附上最终成果的URI。

##### **契约 C2.3: 一审任务分发与报告**
*   **流程图节点:** `C2.3`
*   **交互模式:** `调度器`向`E1, E2, E3, D2`并行分发审核子任务。专家们完成后，调用`POST /v1/scheduler/sub-tasks/{sub_task_id}/complete`提交报告。

##### **契约 C2.4: 上诉流程**
*   **流程图节点:** `C2.4 (alt)`
*   **交互模式:** `情节师`调用`POST /v1/scheduler/tasks/{task_id}/appeal`提起上诉，`调度器`据此创建“争议仲裁”任务分发给`AI上诉法院`。

##### **契约 C3.1: 分发章节撰写任务 (调度器 -> 创作工作坊)**
*   **流程图节点:** `C3.1`
*   **交互模式:** 任务队列。`调度器`在章纲批准后，根据指挥官设定的“战术执行策略”，创建并分发**第一批**“章节撰写”任务。

##### **契约 C3.2: 报告批次完成 (创作工作坊 -> 调度器) [核心修正]**
*   **流程图节点:** `C3.2`
*   **Endpoint:** `POST /v1/scheduler/batches/{batch_id}/report_completion`
*   **核心功能:** `创作工作坊`在完成一个批次的所有任务后，调用此API向`调度器`进行**“批次级”**的报告，这是触发指挥官审核的前提。
*   **请求体 (Request Body) Schema:**
    ```json
    {
      "project_id": "proj_xxx...",
      "completed_task_ids": ["task_comp_chap1", "task_comp_chap2", ...],
      "batch_health_status": "GREEN"
    }
    ```

##### **契约 C3.3: 推送待审核通知 (调度器 -> 控制塔)**
*   **流程图节点:** `C3.3`
*   **交互模式:** `调度器`在收到`C3.2`的报告后，通过WebSocket或通知服务，向`苍穹控制塔`推送一个事件，通知有新的批次等待审核。
*   **UI调用API:** `控制塔`UI收到通知后，会调用`GET /v1/commander/reviews/batch/{batch_id}`来获取批次的详细摘要信息。
*   **响应体 (Response Body) 设计草案:**
    ```json
    {
      "batch_id": "batch_s1_chap_1-10",
      "status": "PENDING_COMMANDER_REVIEW",
      "summary": {
        "chapters_completed": [1, 10],
        "game_models_applied_count": 3,
        "total_k_value_achieved": 15.7,
        "logic_health_status": "GREEN"
      },
      "content_access_uri": "/v1/contents/batch/..." 
    }
    ```

##### **契约 C3.4: 提交反馈与重写指令 (指挥官 -> 调度器)**
*   **流程图节点:** `C3.4 (Loop)`
*   **Endpoint:** `POST /v1/scheduler/batches/{batch_id}/judgment`
*   **核心功能:** 将您的反馈和指令发送给`调度器`，以驱动下一步的工作流。
*   **请求体 (Request Body) 设计草案:**
    ```json
    {
      "judgment_action": "REQUEST_REWRITE",
      "commander_feedback_text": "这批章节的整体节奏偏快...",
      "rewrite_scope": { "start_chapter": 5, "end_chapter": 10 }
    }
    ```
*   **后台流程:**
    1.  `调度器`接收到请求。
    2.  它将`commander_feedback_text`发送给`守护者`的`POST /v4/guardian/internal/interpret_feedback`进行“智能识别”。
    3.  `守护者`返回结构化的“修正指令”。
    4.  `调度器`根据`judgment_action`创建并分发相应的“重写”或“继续生成”任务。