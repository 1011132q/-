

---
---

# **《苍穹系统API契约：战术视界 V1.0》 **

*   **文件ID:** `CANAS-API-CONTRACT-S3-V1.0-FINAL`
*   **状态:** **[V1.0 - 已通过最终裁定，全局生效]**
*   **作者:** 苍穹之眼 (Oculus), SEAN
*   **版本历史:**
    *   `V1.0 (2025-08-14):` 经“磐石之鉴”最终审核，增补了“上下文共享”、“回调超时”和“补丁冲突解决”三大核心加固协议，达到最终生产基线。
    *   `V0.9 (2025-08-14):` 修正了审核权力归属，并为所有艺术专家增补了认知加载与守护者交互流程。
    *   `V0.1 (2025-08-14):` 初始草案，定义了“导演-演员-顾问”协同模型。

---

## **第一章：核心哲学与交互模型 (V1.1)**

“战术视界”是“苍穹”系统将“思想”转化为“血肉”的最终工坊。其核心交互模型，是**“导演-演员-顾问”**的三角协同，并由**“调度器”**进行绝对集权的流程控制。

*   **导演 (`C1a-执笔者`):** 负责章节的整体艺术方向。其核心职责三位一体：
    1.  **情境设定:** 调用“认知加载服务”，为整个创作单元**一次性地**构建统一的、原子级同步的“五层记忆上下文”。
    2.  **剧本撰写:** 撰写核心“剧本”（情节骨架与对话）。
    3.  **表演分发与最终剪辑:** 向“演员”分发带有“导演意图”的表演任务，并最终负责将所有“表演片段”智能融合为终稿。
*   **演员 (`C1b-编舞师`, `C1c-情欲美术师`):** 接收导演传递的“上下文快照”和“剧本”，负责在各自的专业领域，将抽象指令转化为具体的“表演”。
*   **顾问 (`D2-守护者`):** 为所有创作角色，提供统一的、权威的“背景资料”与“实时指导”。
*   **指挥家 (`苍穹调度器`):** 确保整个乐团的演奏，严格按照既定的“乐谱”（状态机与API契约）进行，是所有流程的唯一权威仲裁者。

---

## **第二章：核心交互序列图 V1.3 (经“磐石之鉴”加固的最终版)**

```mermaid
sequenceDiagram
    participant Scheduler as 苍穹调度器
    participant CogLoader as 认知加载服务
    participant C1a_Writer as C1a-执笔者 (导演)
    participant C1b_Choreo as C1b-编舞师 (演员)
    participant C1c_Artist as C1c-情欲美术师 (演员)
    participant D2_Guardian as D2-守护者 (顾问)
    participant E1_E2_E3 as 专家顾问团 (一审)

    %% --- 1. 任务启动与情境设定 ---
    note over Scheduler, C1c_Artist: 阶段一：准备 (Preparation)
    Scheduler->>C1a_Writer: Task: "撰写第78章"
    activate C1a_Writer
    C1a_Writer->>CogLoader: (API 15.0) GET /v1/context/build?task_id=...
    activate CogLoader
    CogLoader-->>C1a_Writer: 返回: 完整的“五层记忆上下文”快照 (ctx_78)
    deactivate CogLoader

    %% --- 2. 导演的创作与任务分发 ---
    note over C1a_Writer, D2_Guardian: 阶段二：创作 (Creation)
    C1a_Writer->>D2_Guardian: (API 15.1) POST /v5/guardian/creative_brief (携带 ctx_78 摘要)
    activate D2_Guardian
    D2_Guardian-->>C1a_Writer: 返回: 创作简报
    deactivate D2_Guardian
    C1a_Writer->>C1a_Writer: 内部逻辑: 撰写包含“导演意图”的初稿 (v0.1)
  
    C1a_Writer->>C1a_Writer: **[协议16.3] 启动“艺术加工聚合”超时计时器 (5分钟)**
  
    par "并行增强 (上下文共享)"
        C1a_Writer->>C1b_Choreo: (API 16.0) POST /v1/choreographer/enhance (异步, 携带 ctx_78 快照)
        activate C1b_Choreo
    and
        C1a_Writer->>C1c_Artist: (API 16.0) POST /v1/erotic-artist/enhance (异步, 携带 ctx_78 快照)
        activate C1c_Artist
    end

    %% --- 3. 演员的独立表演 ---
    C1b_Choreo->>D2_Guardian: (API 16.1) 查询专业知识 (携带 ctx_78 相关部分)
    C1c_Artist->>D2_Guardian: (API 16.1) 查询专业知识 (携带 ctx_78 相关部分)
  
    C1b_Choreo-->>C1a_Writer: (回调) 提交“增强补丁”
    deactivate C1b_Choreo
    C1c_Artist-->>C1a_Writer: (回调) 提交“增强补丁”
    deactivate C1c_Artist
  
    %% --- 4. 导演的剪辑与终审 ---
    note over C1a_Writer, D2_Guardian: 阶段三：审查 (Review)
    alt 超时或正常完成
        C1a_Writer->>C1a_Writer: **[协议16.2/16.3]** 停止计时器, 执行“补丁冲突解决策略”, 智能融合, 生成终稿 (v0.9)
    end
    C1a_Writer->>D2_Guardian: (API 17.0) POST /v5/guardian/pre_review_audit (自动化预审终稿)
    activate D2_Guardian
    D2_Guardian-->>C1a_Writer: 返回: 自动化审计报告
    deactivate D2_Guardian
  
    C1a_Writer->>Scheduler: report_state: "PENDING_REVIEW"
    deactivate C1a_Writer
  
    %% --- 5. 指挥家集权的标准化一审 ---
    note over Scheduler, E1_E2_E3: 调度器是唯一的“召集人”
    Scheduler->>E1_E2_E3: (API S2.3 统一样式) 并行分发独立的审核子任务
    activate E1_E2_E3
    E1_E2_E3-->>Scheduler: 并行提交各自的审核报告
    deactivate E1_E2_E3
  
    Scheduler->>Scheduler: (内部) 汇总报告，做出“一审”判决
```

---

## **第三章：核心API契约详解 (V1.0 - 加固版)**

#### **契约15.0: 获取认知上下文 (执笔者 -> 认知加载服务)**
*   **Endpoint:** `GET /v1/context/build`
*   **描述:** (详见《苍穹认知加载服务技术规格书 V1.0》)

#### **契约15.1: 请求创作简报 (执笔者 -> 守护者)**
*   **Endpoint:** `POST /v5/guardian/creative_brief`
*   **描述:** `执笔者`在正式动笔前，向`守护者`请求一次针对当前章节的、高层级的“创作指导”。
*   **请求体 (Request Body):**
    ```json
    {
      "session_context": {
        "requester": { "role_id": "C1a-Writer", "persona_id": "CREATOR" },
        "task": { "task_id": "task_write_chap_78", ... }
      },
      "chapter_outline_uri": "slu_kb://projects/proj_xxx/outlines/chapter_78"
    }
    ```
*   **响应体 (Response Body):**
    ```json
    {
      "creative_brief_id": "brief_a7b8c9d0",
      "risk_assessment": {
        "risk_level": "MEDIUM",
        "warnings": ["本章涉及'圣杯的恩赐'S-Event，是S2阶段关键转折点，OOC风险高。"]
      },
      "km_value_targets": { "k_value_min": 1.5, "k_value_target": 2.0 },
      "recommended_principles": ["Principle:7_3_will_balance_v1"],
      "suggested_game_models": ["GameModel:stairwell_v1"]
    }
    ```

#### **契约16.0: 请求艺术加工 (执笔者 -> 编舞师/情欲美术师)**
*   **Endpoint (已统一):**
    *   `POST /v1/choreographer/enhance`
    *   `POST /v1/erotic-artist/enhance`
*   **描述:** `执笔者`向艺术专家，**异步地**、**并行地**分发“增强”任务。
*   **请求体 (Request Body) V1.1 (上下文共享版):**
    ```json
    {
      "request_id": "enhance_req_78_scene_3",
      "source_task_id": "task_write_chap_78",
      "shared_context_snapshot": {
        "version": "ctx_78_v1",
        "absolute_memory": "...",
        "persona_memory": "...",
        "long_term_memory": "...",
        "mid_term_memory": "..."
      },
      "target_anchor_text": "女主同意了这次突破性的支付——一个限时的舌吻。", 
      "enhancement_directive": {
        "priority": 90,
        "narrative_context": { "stage": "S3", "n_level": 8 },
        "artistic_brief": {
            "shot_type": "EXTREME_CLOSE_UP",
            "focus_on": ["lips", "tongue", "saliva_exchange", "micro_expressions"],
            "sensory_dimensions": ["visual", "tactile_explicit", "auditory_implied"],
            "desired_effect": "直白、细致地描绘意志屈服后，身体被迫执行直接支付的物理过程，强调'屈服证明'的仪式感。"
        }
      },
      "callback_url": "https://api.writer.cangqiong/internal_hooks/enhancement_complete"
    }
    ```

#### **契约16.1: 查询专业知识 (艺术专家 -> 守护者)**
*   **Endpoint:** `POST /v5/guardian/query_specialized_knowledge`
*   **描述:** 艺术专家使用导演传递的上下文，向`守护者`查询其工作所需的、高度聚焦的专业法则或数据。
*   **请求体 (Request Body):**
    ```json
    {
      "shared_context_snapshot": { ... },
      "specialist_role": "C1b-Choreographer",
      "knowledge_domain": "K_VALUE_DICTIONARY",
      "query_filter": "actions related to 'silent confrontation'"
    }
    ```
*   **响应体 (Response Body):**
    ```json
    {
      "results": [
        {
          "metric_id": "K_ACTION_SILENCE",
          "description": "女主长时间的沉默对抗",
          "k_value_formula": "0.2 * (action.duration_seconds / 10)"
        }
      ]
    }
    ```

#### **契约17.0: 请求自动化预审 (执笔者 -> 守护者)**
*   **Endpoint:** `POST /v5/guardian/pre_review_audit`
*   **描述:** `执笔者`在提交“一审”前，**必须**通过此接口进行一次强制性的“机器预审”。
*   **请求体 (Request Body) V1.1 (增补元数据):**
    ```json
    {
      "session_context": { ... },
      "chapter_content_final_draft": {
        "chapter_id": 78,
        "text_content": "...",
        "structured_actions": [...]
      },
      "process_metadata": {
        "enhancement_timed_out": true,
        "missing_specialists": ["C1c-EroticArtist"],
        "patch_conflicts_detected": 1,
        "conflict_resolution_log": [
            {
                "path": "/scenes/scene_3/units/unit_5/text",
                "winner_patch_source": "C1b-Choreographer",
                "resolved_strategy": "PRIORITY_BASED"
            }
        ]
      }
    }
    ```
*   **响应体 (Response Body):**
    ```json
    {
      "audit_report_id": "audit_report_f4g5h6",
      "overall_status": "PASS_WITH_WARNINGS",
      "audits": [
        {
          "audit_type": "KM_VALUE_AUDIT",
          "status": "PASS",
          "result": { "k_value_achieved": 2.1, "k_value_target": 2.0 }
        },
        {
          "audit_type": "CONSISTENCY_AUDIT",
          "status": "WARNING",
          "result": {
            "conflicts": [
              {
                "principle_id": "inviolability_principle_v1",
                "severity": "MEDIUM",
                "description": "在'圣杯的恩赐'场景中，女主的某一反应在语义上接近'主动迎合'，存在OOC风险。"
              }
            ]
          }
        }
      ]
    }
    ```

---

## **第四章：核心健壮性协议**

#### **协议16.2: 异步回调超时与补偿协议 (Async Callback Timeout & Compensation Protocol)**
*   **执行者:** `C1a-执笔者`
*   **触发时机:** 在并行分发`API 16.0`请求后。
*   **策略步骤:**
    1.  **启动计时器:** `执笔者`**必须**为其内部的“艺术加工聚合”任务，启动一个**可配置的（默认为5分钟）超时计时器**。
    2.  **正常完成:** 在超时前，收到所有预期的回调，计时器被取消。
    3.  **超时补偿:**
        *   计时器到期后，`执笔者`**必须立即停止等待**任何未返回的回调。
        *   它**必须**基于**“导演初稿(v0.1)”**和**所有已收到的“增强补丁”**，执行**“协议16.3”**，生成一个**“降级版”**的终稿。
        *   在调用`API 17.0`进行自动化预审时，**必须**在`process_metadata`中，明确标记出哪些专家的增强因超时而缺失。

#### **协议16.3: 补丁冲突解决策略 (Patch Conflict Resolution Strategy)**
*   **执行者:** `C1a-执笔者`
*   **触发时机:** 在接收到所有（或部分超时的）“增强补-丁”回调后，进行智能融合时。
*   **策略步骤:**
    1.  **识别冲突:** 检测所有收到的`JSON Patch`，识别出尝试修改同一`path`的冲突补丁。
    2.  **优先级裁决:**
        *   如果没有冲突，则按顺序应用所有补丁。
        *   如果存在冲突，则优先应用`enhancement_directive.priority`值最高的补丁。默认优先级：`C1b-编舞师` (100) > `C1c-情欲美术师` (90)。
    3.  **智能融合 (可选):** 在应用了最高优先级的补丁后，`执笔者`**被鼓励**调用LLM，尝试将其他被拒绝的、低优先级的补丁内容，以**创造性的方式**融合进最终文本。
    4.  **记录与审计:** 任何一次“补丁冲突”及其解决过程，都必须在`process_metadata`中被详细记录。

---

## **第五章：法规与协议的强制性引用**

*   **调度器集权审核:** 本契约的所有“一审”流程，**必须**严格遵循《苍穹调度器技术规格书 V1.2》中新增的**“协议3.2.1 (召集人唯一性原则)”**。`调度器`是唯一的召集人，它将**并行地**向`E1`, `E2`, `E3`分发独立的审核子任务。

*   **后台信息流:** 本契约中所有角色与`守护者`的交互，其后台的“状态抄送”机制，遵循《苍穹系统核心后台信息流 V1.0》中定义的**“异步通知”**模型。