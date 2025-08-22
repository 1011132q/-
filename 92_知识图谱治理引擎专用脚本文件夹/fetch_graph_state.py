import json
import sys
from neo4j import GraphDatabase, basic_auth

# --- 配置 (与 execute_sync.py 保持一致) ---
NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "q83311206"
NEO4J_DATABASE = "neo4j"
PROJECT_ID = "cangqiong_system_v1"

def fetch_current_graph_state():
    """
    连接到 Neo4j 数据库，查询指定 project_id 的所有 Document 节点，
    并将结果以 JSON 格式输出到标准输出。
    """
    driver = None
    try:
        # 1. 准备查询
        fetch_query = """
        MATCH (d:Document {project_id: $pid})
        RETURN d.id AS id, d.path AS path, d.checksum AS checksum
        """

        # 2. 连接数据库并执行
        driver = GraphDatabase.driver(NEO4J_URI, auth=basic_auth(NEO4J_USER, NEO4J_PASSWORD))
        with driver.session(database=NEO4J_DATABASE) as session:
            print(f"连接到数据库 '{NEO4J_DATABASE}'...", file=sys.stderr)
            
            results = session.run(fetch_query, pid=PROJECT_ID)
            
            # 将结果转换为字典列表
            documents_in_graph = [record.data() for record in results]
            
            # 3. 将结果以JSON格式打印到标准输出
            json.dump(documents_in_graph, sys.stdout, indent=2, ensure_ascii=False)
            
            print(f"\n成功从图谱中获取 {len(documents_in_graph)} 个文档节点的状态。", file=sys.stderr)

    except ImportError:
        print("\n错误: 'neo4j' Python库未安装。请先运行: pip install neo4j", file=sys.stderr)
    except Exception as e:
        print(f"\n从数据库获取状态失败: {e}", file=sys.stderr)
    finally:
        if driver:
            driver.close()

if __name__ == "__main__":
    fetch_current_graph_state()