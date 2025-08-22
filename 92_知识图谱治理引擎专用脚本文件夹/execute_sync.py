import os
import json
from neo4j import GraphDatabase, basic_auth

# --- 配置 ---
NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "q83311206"
NEO4J_DATABASE = "neo4j"
MANIFEST_PATH = "10完美流程原型/sync_manifest.json"

def run_sync_automation():
    """
    读取本地 manifest 文件，并将其作为参数传递给 Cypher 查询，
    以实现无 APOC 依赖的自动化同步。
    """
    try:
        # 1. 在 Python 中读取并解析 manifest 文件
        print(f"正在读取清单文件: {MANIFEST_PATH}")
        with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
            manifest_data = json.load(f)
        
        files_to_sync = manifest_data.get("files", [])
        project_id = manifest_data.get("project_id")

        if not files_to_sync or not project_id:
            print("错误: 清单文件格式不正确或内容为空。")
            return

        # 2. 准备参数化的 Cypher 查询
        # 约束创建查询
        constraint_queries = [
            "CREATE CONSTRAINT document_key IF NOT EXISTS FOR (d:Document) REQUIRE (d.id, d.project_id) IS UNIQUE",
            "CREATE CONSTRAINT section_key IF NOT EXISTS FOR (s:Section) REQUIRE (s.slug, s.document_id, s.project_id) IS UNIQUE"
        ]
        
        # 数据同步查询 (增强版，包含章节和引用处理)
        sync_query = """
        // 接收来自 Python 脚本的参数 $pid 和 $files
        UNWIND $files AS file
        
        // --- 阶段 1: 同步Document节点 ---
        WITH $pid AS pid, file, lower(replace(file.path, ' ', '-')) AS normalized_id
        MERGE (d:Document {id: normalized_id, project_id: pid})
        // 记录旧的checksum，用于判断是否需要清理孤儿章节
        WITH d, file, pid, d.checksum AS oldChecksum
        SET
            d.path = file.path,
            d.checksum = file.checksum,
            d.mtime = file.mtime,
            d.size = file.size,
            d.zone = file.zone,
            d.last_synced_at = timestamp(),
            d.evidence = CASE WHEN oldChecksum IS NULL THEN 'sync:created' ELSE 'sync:updated' END
        
        // --- 阶段 2: 孤儿章节清理 (仅当checksum变化时触发) ---
        // 如果文件checksum发生变化，则清理该文档下所有不再存在的章节
        WITH d, file, pid, oldChecksum
        WHERE oldChecksum IS NULL OR oldChecksum <> file.checksum
        OPTIONAL MATCH (d)-[r:CONTAINS]->(orphan:Section)
        // 将新章节的slugs收集到一个列表中
        WITH d, file, pid, collect(orphan) AS oldSections, [s IN file.sections | s.slug] AS newSlugs
        // **修正**: 使用列表推导式先过滤出孤儿节点，再执行删除
        WITH d, file, pid, [orphan IN oldSections WHERE NOT orphan.slug IN newSlugs] AS orphansToDelete
        FOREACH (o IN orphansToDelete | DETACH DELETE o)

        // --- 阶段 3: 同步章节和CONTAINS关系 ---
        // 使用 WITH 将 d 和 file 传递到下一个上下文中
        WITH d, file, pid
        UNWIND (CASE WHEN file.sections IS NULL THEN [] ELSE file.sections END) AS section
        // 创建或更新Section节点
        MERGE (s:Section {slug: section.slug, document_id: d.id, project_id: pid})
        SET
            s.title = section.title,
            s.start_line = section.start_line,
            s.end_line = section.end_line,
            s.hash = section.hash
        // 创建或更新CONTAINS关系
        MERGE (d)-[:CONTAINS]->(s)

        // --- 阶段 4: 同步引用和REFERENCES关系 ---
        WITH d, file, pid
        UNWIND (CASE WHEN file.references IS NULL THEN [] ELSE file.references END) AS ref_path
        // 规范化被引用文件的ID
        WITH d, pid, lower(replace(ref_path, ' ', '-')) AS ref_id
        // 确保被引用的文档节点存在 (如果不存在则创建一个存根)
        MERGE (ref_d:Document {id: ref_id, project_id: pid})
        // 创建引用关系
        MERGE (d)-[:REFERENCES]->(ref_d)

        RETURN count(DISTINCT d) AS documents_processed
        """

        # 3. 连接数据库并执行
        driver = GraphDatabase.driver(NEO4J_URI, auth=basic_auth(NEO4J_USER, NEO4J_PASSWORD))
        with driver.session(database=NEO4J_DATABASE) as session:
            print("已连接到数据库。正在执行同步...")
            
            # 首先确保约束存在
            print("  - 步骤 1/3: 确保唯一性约束存在...")
            for query in constraint_queries:
                session.run(query)
            print("      约束已确认。")

            # 然后执行数据同步，并传入参数
            print(f"  - 步骤 2/3: 同步 {len(files_to_sync)} 个文件...")
            result = session.run(sync_query, files=files_to_sync, pid=project_id)
            summary = result.single()
            
            print("\n-----------------------------------------")
            print("自动化同步执行成功！")
            if summary:
                print(f"结果: 成功处理了 {summary['documents_processed']} 个文档节点。")
            print("-----------------------------------------")

    except FileNotFoundError:
        print(f"错误: 清单文件未找到: {MANIFEST_PATH}")
    except ImportError:
        print("\n错误: 'neo4j' Python库未安装。请先运行: pip install neo4j")
    except Exception as e:
        print(f"\n自动化执行失败: {e}")
    finally:
        if 'driver' in locals() and driver:
            driver.close()

if __name__ == "__main__":
    run_sync_automation()