import json
import sys
from neo4j import GraphDatabase, basic_auth
from collections import defaultdict

# --- 配置 ---
NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "q83311206"
NEO4J_DATABASE = "neo4j"
PROJECT_ID = "cangqiong_system_v1"

def build_tree(paths):
    """从路径列表构建一个嵌套的字典树，并安全地跳过空路径。"""
    tree = lambda: defaultdict(tree)
    root = tree()
    for path in paths:
        if path is None:
            # 如果路径为空，则跳过此条目
            continue
        parts = path.split('/')
        node = root
        for part in parts:
            node = node[part]
    return root

def print_tree(node, indent=""):
    """打印字典树结构。"""
    items = sorted(node.items())
    for i, (name, subtree) in enumerate(items):
        connector = "└── " if i == len(items) - 1 else "├── "
        print(f"{indent}{connector}{name}")
        if isinstance(subtree, defaultdict):
            new_indent = indent + ("    " if i == len(items) - 1 else "│   ")
            print_tree(subtree, new_indent)

def visualize_graph_structure():
    """连接到 Neo4j，查询文档路径，并以树状结构打印。"""
    driver = None
    try:
        fetch_query = """
        MATCH (d:Document {project_id: $pid})
        RETURN d.path AS path
        ORDER BY d.path
        """
        driver = GraphDatabase.driver(NEO4J_URI, auth=basic_auth(NEO4J_USER, NEO4J_PASSWORD))
        with driver.session(database=NEO4J_DATABASE) as session:
            print(f"连接到数据库 '{NEO4J_DATABASE}' 并查询项目 '{PROJECT_ID}' 的结构...", file=sys.stderr)
            results = session.run(fetch_query, pid=PROJECT_ID)
            paths = [record["path"] for record in results]
            
            if not paths:
                print("知识库中未找到该项目的任何文档。")
                return

            print(f"\n从知识图谱中检索到 {len(paths)} 个文档，结构如下：")
            print("="*40)
            
            path_tree = build_tree(paths)
            # ... (print_tree call remains the same) ...
            root_folder = next(iter(path_tree))
            print(f"{root_folder}/")
            print_tree(path_tree[root_folder], " ")
            print("="*40)

            # --- 新增：验证互联性 ---
            print("\n正在验证知识图谱互联性 (抽样检查)...")
            verify_connectivity(session)
            print("="*40)


    except Exception as e:
        print(f"\n查询失败: {e}", file=sys.stderr)
    finally:
        if driver:
            driver.close()

def verify_connectivity(session):
    """抽样查询节点间的关系来验证互联性。"""
    connectivity_query = """
    // 随机选择5个文档节点
    MATCH (d:Document {project_id: $pid})
    WITH d LIMIT 5
    // 查找它们包含的章节
    OPTIONAL MATCH (d)-[:CONTAINS]->(s:Section)
    // 查找它们引用的其他文档
    OPTIONAL MATCH (d)-[:REFERENCES]->(d2:Document)
    RETURN d.path AS document, collect(DISTINCT s.title) AS sections, collect(DISTINCT d2.path) AS references
    """
    results = session.run(connectivity_query, pid=PROJECT_ID)
    
    found_relations = False
    for record in results:
        doc = record["document"]
        sections = record["sections"]
        references = record["references"]
        
        if sections or references:
            found_relations = True
            print(f"\n📄 文档: {doc}")
            if sections:
                print("  │")
                print("  ├── 包含章节:")
                for sec in sections[:3]: # 最多显示3个
                    print(f"  │   └── {sec}")
                if len(sections) > 3:
                    print("  │       ...")
            if references:
                print("  │")
                print("  └── 引用文档:")
                for ref in references[:3]: # 最多显示3个
                    print(f"      └── {ref}")
                if len(references) > 3:
                    print("          ...")
    
    if not found_relations:
        print("\n[!] 未在抽样中发现任何 :CONTAINS 或 :REFERENCES 关系。")
        print("    可能原因：1. 上一次同步未启用语义链接。 2. 文档内容中没有可供解析的章节标题或链接。")
    else:
        print("\n[✓] 抽样检查通过！知识图谱已建立互联关系。")


if __name__ == "__main__":
    visualize_graph_structure()