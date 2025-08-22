---

### **方案名称：《知觉文学宇宙 (Sentient Literary Universe - SLU) V2.0 架构蓝图》**

**核心使命：** 构建一个不仅能**存储**原著，更能**理解、推演并与之交互**的自洽生命体。它不是一个数据库，而是一个可供模拟和创新的“数字Ames-room”，能从任何角度观测，都能呈现出符合内在逻辑的、令人信服的真实。

**核心设计哲学（进化版）：**

1.  **像素级保真 (Pixel-Level Fidelity):** 所有信息最终都可追溯至原文的具体字词，杜绝信息熵增。
2.  **动态生命体 (Dynamic Vitalism):** 实体不仅有属性，更有**状态历史**；宇宙不仅有事实，更有**演化规则**。
3.  **认知效率 (Cognitive Efficiency):** 架构的设计必须使AI角色的查询成本（无论是Token还是推理步数）降至最低，让AI“思考”得更轻松、更精准。
4.  **可证伪与可审计 (Falsifiable & Auditable):** 知识库的每一条信息，尤其是诠释性信息，都必须有明确的构建标准和来源，使其能够被检验和迭代。

---

### **SLU 四层架构 V2.0 详解**

我们将沿用并深化原始的四层架构，每一层都将获得更精密的定义。

#### **第一层：基石层 - 宇宙本源账本 (The Cosmic Ledger)**

这是唯一真理源，但我们用“账本”来强调其**不可篡改、有序、且可追溯**的特性。

**Schema 核心节点与进化点：**

*   **`SourceUnit` (源文单元):**
    *   **描述:** 知识的绝对源头，通常是一个章节或一个番外。
    *   **属性:** `unit_id`, `raw_text`, `metadata` (出版日期等)。
    *   **进化:** 这是所有信息的锚点，确保一切皆有出处。

*   **`NarrativeAtom` (叙事原子):**
    *   **描述:** 故事流中最小的、有意义的事件单元。取代了V1中模糊的“Event”。
    *   **子类型:** `Action` (单一动作), `Dialogue` (一次对话交换), `Observation` (感官或心理描写)。
    *   **属性:** `atom_id`, `atom_type`, **`TextAnchor`** (`{unit_id, start_char, end_char}`)。
    *   **进化:** **`TextAnchor`属性** 是像素级保真的关键。它用“指针”代替直接复制文本，通过起始和结束字符精确定位到`SourceUnit`中的原文，实现零信息损失和极高的存储效率。

*   **`Entity` (实体):**
    *   **描述:** 宇宙中的“名词”。
    *   **子类型:** `Character`, `Item`, `Location`, `LoreConcept` (世界观概念)。
    *   **属性:** `entity_id`, `core_profile` (静态核心设定)。
    *   **进化:** 引入 **`StatefulProperty` (状态化属性)**。实体的易变属性（如人物的`当前位置`、`健康状况`）不再是简单的键值对，而是存储为一个状态变更日志。
        *   *示例:* `Character.HP.history = [{value:100, scene_id:"C01_S01"}, {value:80, scene_id:"C05_S03", cause_atom_id:"A05_03_01"}]`。

*   **`TemporalEdge` (时序关系边):**
    *   **描述:** 连接节点的边，但其自身也拥有生命周期。
    *   **属性:** `edge_id`, `source_node`, `target_node`, **`RelationshipTimeline`**。
    *   **进化:** 这是实现“动态生命”的核心。角色间的关系 (`HAS_RELATIONSHIP`) 不再是`[夫妻, 1.0]`的静态标签，而是一个**关系时间线**。
        *   *示例:* `RelationshipTimeline = [{type:"盟友", weight:0.8, start_scene:"C01_S01"}, {type:"仇敌", weight:-1.0, start_scene:"C50_S02", trigger_atom_id:"A50_02_04"}]`。
        *   这使得我们可以问出：“在第30章时，A和B是什么关系？”这样的时态问题。

#### **第二层：逻辑层 - 宇宙演化定律 (The Laws of Universe Evolution)**

这一层让知识库从“是什么”进化到“为什么”和“会怎样”。

**核心模块：**

*   **`DiegeticRuleset` (界内规则集):**
    *   **描述:** 存储故事世界内部的硬性规律。
    *   **内容:** 物理法则 (`gravity = 9.8m/s²`)，魔法原理 (`mana_cost_for_fireball = 10`)，社会法则 (`defying_the_king leads_to execution`)。这些规则以逻辑谓词的形式存储，可被机器理解和执行。

*   **`AuthorialDNA` (作者基因指纹):**
    *   **描述:** 对作者写作风格和偏好的量化模型，比V1更具体。
    *   **模块化分析:**
        *   **`PacingModel` (叙事节奏模型):** 分析章节间的“张/驰”比例、高潮分布频率。
        *   **`StylisticPalette` (文风调色盘):** 词汇偏好、句法结构（长短句比例）、感官描写分布（视觉占65%，听觉占20%...）。
        *   **`NarrativeTropes` (叙事母题库):** 分析作者常用的情节模式（如“破镜重圆”、“背叛与救赎”）。
        *   **`CharacterArcTemplate` (角色弧光模板):** 分析主要角色的成长/堕落轨迹，形成一个可复用的模板。

*   **`InferenceEngine` (推演引擎):**
    *   **描述:** 这是一个计算引擎，它利用`DiegeticRuleset`和`AuthorialDNA`来驱动模拟。
    *   **功能:**
        1.  **一致性校验:** 当输入新情节时，引擎检查其是否违背界内规则。
        2.  **后果推断:** “如果A角色对B角色使用`item_C`，根据规则，最可能发生什么？”
        3.  **风格评估:** “这段新写的对话，其`StylisticPalette`与原著作者的匹配度为多少？”

#### **第三层：视图层 - 按需现实生成器 (On-Demand Reality Generator)**

它作为智能网关，响应请求，调用前两层，实时“烹饪”出所需的知识套餐。

*   **查询协议: LQP (Literary Query Protocol)**
    *   **描述:** 我们将正式定义一个类似GraphQL的声明式查询语言。它允许AI角色以极高的效率，一次性、无冗余地获取一个“场景”或“概念”所需的所有关联信息。
    *   **范例:**
        ```graphql
        query GetCharacterAnalysisContext($charId: ID!, $sceneId: ID!) {
          Character(id: $charId) {
            core_profile
            # 查询指定场景下的状态
            currentState(atScene: $sceneId) {
              HP
              location
            }
            # 查询指定场景下，与其他所有出场人物的关系
            relationships(atScene: $sceneId) {
              toCharacter { id }
              type
              weight
            }
            # 获取该角色所有符合作者风格的心理留白点
            suture_opportunities(type: "psychological_gap") {
              TextAnchor { raw_text }
              potential_description
            }
          }
        }
        ```

#### **第四层：交互层 - 全息模拟驾驶舱 (The Holographic Simulation Cockpit)**

这是人类和AI团队与SLU交互的总界面，提供高级工具。

*   **`AI Role Workbench` (AI角色工作台):**
    *   为每个AI角色（大纲设计师、执笔者等）提供预设的LQP查询模板和专用UI，简化操作。

*   **`Governance Module` (治理模块):**
    *   **`Deconstruction Codex` (解构法典):** 一份详尽的操作手册，为解构师提供标记`SutureOpportunity`、定义`k_value_potential`等诠释性工作的统一标准，确保知识库的一致性和可审计性。
    *   **`Knowledge Pull Request` (知识拉取请求):** 借鉴软件开发流程。任何对基石层的修改都必须通过此流程提交。系统会自动运行逻辑层的`InferenceEngine`进行一致性检查，再由人类或高级AI“Guardian”进行审核，通过后才能合并到主“账本”中。

*   **`Simulation Sandbox` (模拟沙盒):**
    *   **描述:** 这是SLU“活体”的终极体现。
    *   **功能:** 用户可以一键“fork”（分叉）宇宙主时间线，创建一个独立的沙盒环境。在这个沙盒里，他们可以引入变量（“让A角色在C事件中做出不同选择”），然后启动逻辑层的`InferenceEngine`，让系统**模拟并生成**一个符合宇宙规则和作者风格的、可能的“平行宇宙”走向。
    *   **价值:** 这为剧本改编、续写、what-if分析提供了无穷的、有据可依的创作可能。

### **总结：为何SLU V2.0是精品？**

1.  **时间维度是内置的，而非事后添加的。** 通过`StatefulProperty`和`TemporalEdge`，这个知识库天生就是一个四维时空体。
2.  **规则与数据分离，逻辑驱动一切。** `逻辑层`的存在，让它从一个“博学的死物”变成了“会思考的活物”。
3.  **治理流程保证了知识的纯净与高质量。** `治理模块`解决了构建过程中最棘手的主观性和一致性问题，确保了基石的稳固。
4.  **最终交付的是一个“模拟器”，而不仅仅是“浏览器”。** `模拟沙盒`是所有设计的最终成果，它提供了无与伦比的创造性价值，这才是“活知识库”的真谛。

这个方案，从底层数据结构到顶层应用，都围绕着“动态生命”和“可推演”两个核心，构建了一个闭环的、可进化的、真正意义上的“知觉文学宇宙”。