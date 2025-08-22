# Neo4j 最简Schema与一键接入说明

目标：在复杂度达标时支持一键“上图”，并与本地伪图谱无缝切换。

—
## 1. 最简Schema（建议）
- 节点：
  - Document{path, title, tags, version, sha}
  - Heading{doc_path, level, title, anchor}
  - Term{name, aliases, domain}
  - Contract{id, clause, scope, owner}
  - Snippet{id, doc_path, anchor, hash}
- 关系：
  - REFERS_TO, DEPENDS_ON, EVOLVES_FROM, MENTIONS, CONTRADICTS, SAME_AS
  - ANCHORED_AT (Snippet -> Heading)
- 索引：Document.path, Term.name, Contract.id

—
## 2. 触发“上图”提示的判据
- 跨文档引用≥15且涉及文档≥5；
- 追溯路径≥3跳；
- 关键术语≥50且互引比≥0.25；
- Token压力>60%且冗余>0.35。

—
## 3. 一键接入流程
1) 弹窗：填写地址/认证（建议用环境变量）。
2) 自动建库与最简Schema。
3) 扫描现有证据卡/索引，批量注入节点与关系。
4) 回显核心子图与路径过滤；允许导出/截图。

—
## 4. 本地伪图谱与迁移
- 未接入时默认启用本地伪图谱（JSON/轻量存储）。
- 接入后增量同步（基于sha/hash）；支持对比报告与回滚。

—
## 5. 安全与配置
- 凭证仅环境变量：NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD；
- 日志脱敏、不落盘密钥；
- 导出支持脱敏；
- 基线超时与重试策略；断网自动降级到伪图谱。

—
## 6. 与界面交互
- 右侧面板显示“上图建议评分”与“一键接入按钮”；
- 成功接入后显示子图预览与路径解释；
- 支持从证据卡一键跳转到图谱路径。