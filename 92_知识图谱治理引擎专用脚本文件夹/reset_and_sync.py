import os
import json
from neo4j import GraphDatabase, basic_auth

# --- 配置 ---
NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "q83311206"
NEO4J_DATABASE = "neo4j"
MANIFEST_PATH = "10完美流程原型/sync_manifest.json"

def reset_and_sync():
    """
    清理所有旧节点并重新同步最新的34个文件
    """
    try:
        # 1. 读取清单文件
        print(f"正在读取清单文件: {MANIFEST_PATH}")
        with open(MANIFEST_PATH, 'r', encoding='utf-8') as f:
            manifest_data = json.load(f)
        
        files_to_sync = manifest_data.get("files", [])
        project_id = manifest_data.get("project_id")

        if not files_to_sync or not project_id:
            print("错误: 清单文件格式不正确或内容为空。")
            return

        # 2. 连接数据库
        driver = GraphDatabase.driver(NEO4J_URI, auth=basic_auth(NEO4J_USER, NEO4J_PASSWORD))
        
        with driver.session(database=NEO4J_DATABASE) as session:
            print("已连接到数据库。正在执行重置和同步...")
            
            # 3. 清理旧数据（仅清理当前项目的节点）
            print("  - 步骤 1/4: 清理旧数据...")
            cleanup_query = """
            MATCH (n {project_id: $pid})
            DETACH DELETE n
            """
            result = session.run(cleanup_query, pid=project_id)
            deleted_count = result.consume().counters.nodes_deleted
            print(f"      已删除 {deleted_count} 个旧节点")

            # 4. 重新创建约束
            print("  - 步骤 2/4: 重新创建约束...")
            constraint_queries = [
                "CREATE CONSTRAINT document_key IF NOT EXISTS FOR (d:Document) REQUIRE (d.id, d.project_id) IS UNIQUE",
                "CREATE CONSTRAINT section_key IF NOT EXISTS FOR (s:Section) REQUIRE (s.slug, s.document_id, s.project_id) IS UNIQUE"
            ]
            for query in constraint_queries:
                session.run(query)
            print("      约束已重新创建")

            # 5. 同步新数据
            print(f"  - 步骤 3/4: 同步 {len(files_to_sync)} 个新文件...")
            sync_query = """
            // 接收来自 Python 脚本的参数 $pid 和 $files
            UNWIND $files AS file
            
            // --- 阶段 1: 同步Document节点 ---
            WITH $pid AS pid, file, lower(replace(file.path, ' ', '-')) AS normalized_id
            MERGE (d:Document {id: normalized_id, project_id: pid})
            SET
                d.path = file.path,
                d.checksum = file.checksum,
                d.mtime = file.mtime,
                d.size = file.size,
                d.zone = file.zone,
                d.last_synced_at = timestamp(),
                d.evidence = 'sync:created'
            
            // --- 阶段 2: 同步章节和CONTAINS关系 ---
            WITH d, file, pid
            UNWIND (CASE WHEN file.sections IS NULL THEN [] ELSE file.sections END) AS section
            // 创建Section节点
            MERGE (s:Section {slug: section.slug, document_id: d.id, project_id: pid})
            SET
                s.title = section.title,
                s.start_line = section.start_line,
                s.end_line = section.end_line,
                s.hash = section.hash,
                s.evidence = 'sync:created'
            // 创建CONTAINS关系
            MERGE (d)-[:CONTAINS]->(s)
            
            // --- 阶段 3: 同步引用和REFERENCES关系 ---
            WITH d, file, pid
            UNWIND (CASE WHEN file.references IS NULL THEN [] ELSE file.references END) AS ref_path
            // 规范化被引用文件的ID
            WITH d, pid, lower(replace(ref_path, ' ', '-')) AS ref_id
            // 确保被引用的文档节点存在
            MERGE (ref_d:Document {id: ref_id, project_id: pid})
            ON CREATE SET ref_d.evidence = 'sync:stub'
            // 创建引用关系
            MERGE (d)-[:REFERENCES]->(ref_d)
            
            RETURN count(DISTINCT d) AS documents_processed
            """
            
            result = session.run(sync_query, files=files_to_sync, pid=project_id)
            summary = result.single()
            
            if summary:
                docs_processed = summary['documents_processed'] or 0
                print(f"      已处理 {docs_processed} 个文档节点")

            # 6. 建立额外链接关系
            print("  - 步骤 4/4: 建立额外链接关系...")
            link_query = """
            MATCH (d:Document {project_id: $pid})
            WITH d, $pid AS pid
            
            // 建立语义链接（基于文件路径模式）
            WITH d, pid
            WHERE d.path CONTAINS '宪章' OR d.path CONTAINS '技术规格'
            MATCH (other:Document {project_id: pid})
            WHERE other <> d AND (other.path CONTAINS '实现' OR other.path CONTAINS '原型')
            MERGE (other)-[:IMPLEMENTS_SCHEMA]->(d)
            
            // 建立版本演化链接（基于文件名模式）
            WITH d, pid
            WHERE d.path CONTAINS 'V'
            WITH d, pid, 
                 CASE 
                     WHEN d.path CONTAINS 'V1.0' THEN 'V0.9'
                     WHEN d.path CONTAINS 'V1.1' THEN 'V1.0'
                     WHEN d.path CONTAINS 'V1.2' THEN 'V1.1'
                     ELSE NULL
                 END AS prev_version
            WHERE prev_version IS NOT NULL
            MATCH (prev:Document {project_id: pid})
            WHERE prev.path CONTAINS prev_version AND prev <> d
            MERGE (d)-[:PREVIOUS_VERSION]->(prev)
            
            RETURN '链接建立完成' AS status
            """
            
            session.run(link_query, pid=project_id)
            print("      额外链接关系已建立")

            print("\n================================")
            print("重置和同步执行成功！")
            print("================================")

    except FileNotFoundError:
        print(f"错误: 清单文件未找到: {MANIFEST_PATH}")
    except ImportError:
        print("\n错误: 'neo4j' Python库未安装。请先运行: pip install neo4j")
    except Exception as e:
        print(f"\n重置和同步失败: {e}")
        import traceback
        traceback.print_exc()
    finally:
        if 'driver' in locals() and driver:
            driver.close()

if __name__ == "__main__":
    reset_and_sync()