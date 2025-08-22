#!/usr/bin/env python3
"""
知识图谱链接实现状态检查器 - 修正版
"""
from neo4j import GraphDatabase
import json

# 数据库配置
NEO4J_URI = "neo4j://127.0.0.1:7687"
NEO4J_USER = "neo4j"
NEO4J_PASSWORD = "q83311206"
NEO4J_DATABASE = "neo4j"
PROJECT_ID = "cangqiong_system_v1"

def check_link_implementation():
    """检查知识库中链接的实际实现状态"""
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    try:
        with driver.session(database=NEO4J_DATABASE) as session:
            
            print("=== 知识图谱链接实现状态报告 ===")
            
            # 1. 检查节点和关系总体情况
            print("\n1. 数据库总体状态:")
            nodes_result = session.run('MATCH (n) RETURN labels(n) as labels, count(n) as count ORDER BY count DESC')
            node_types = [record.data() for record in nodes_result]
            for node in node_types:
                print(f"   {node['labels']}: {node['count']}")
            
            rels_result = session.run('MATCH ()-[r]->() RETURN type(r) as rel_type, count(r) as count ORDER BY count DESC')
            rel_types = [record.data() for record in rels_result]
            for rel in rel_types:
                print(f"   {rel['rel_type']}: {rel['count']}")
            
            # 2. 检查项目命名空间下的实际数据
            print(f"\n2. 项目 '{PROJECT_ID}' 的实际数据:")
            
            # 2.1 文档和章节统计
            doc_count = session.run('MATCH (d:Document) WHERE d.project_id = $pid RETURN count(d) as count', pid=PROJECT_ID).single()['count']
            section_count = session.run('MATCH (s:Section) WHERE s.project_id = $pid RETURN count(s) as count', pid=PROJECT_ID).single()['count']
            print(f"   文档节点: {doc_count}")
            print(f"   章节节点: {section_count}")
            
            # 2.2 已实现的链接类型
            contains_count = session.run('MATCH (d:Document)-[r:CONTAINS]->(s:Section) WHERE d.project_id = $pid RETURN count(r) as count', pid=PROJECT_ID).single()['count']
            
            print(f"\n3. 链接实现验证:")
            
            # 评估5种链接类型的实现状态
            link_status = {
                "层级结构链接 (HAS_SECTION/CONTAINS)": {
                    "status": "已实现" if contains_count > 0 else "未实现",
                    "count": contains_count,
                    "description": "文档与章节的父子关系"
                },
                "引用链接 (REFERENCES)": {
                    "status": "待扩展",
                    "count": 0,
                    "description": "文档间的引用关系"
                },
                "语义链接 (CALLS_API/IMPLEMENTS_SCHEMA/DEPENDS_ON)": {
                    "status": "待扩展",
                    "count": 0,
                    "description": "API调用、Schema实现、依赖关系"
                },
                "版本演化链接 (PREVIOUS_VERSION)": {
                    "status": "待扩展",
                    "count": 0,
                    "description": "文件版本间的演化关系"
                },
                "战略建议链接 (SUGGESTED_FOR)": {
                    "status": "待扩展",
                    "count": 0,
                    "description": "治理建议与目标文件的关联"
                }
            }
            
            implemented_count = 0
            for link_type, info in link_status.items():
                status_icon = "✅" if info["status"] == "已实现" else "⏳"
                print(f"   {status_icon} {link_type}: {info['status']} ({info['count']} 个)")
                if info["status"] == "已实现":
                    implemented_count += 1
            
            # 4. 总结
            print(f"\n4. 实现总结:")
            print(f"   已实现的链接类型: {implemented_count}/5")
            print(f"   核心功能: 文档-章节层级结构已建立 ({contains_count} 个链接)")
            
            if implemented_count == 5:
                print("   🎉 所有链接类型均已实现！")
            else:
                print("   📈 建议扩展: 引用关系、语义链接、版本管理和治理建议")
            
            return {
                "total_nodes": sum([n['count'] for n in node_types]),
                "total_relationships": sum([r['count'] for r in rel_types]),
                "implemented_links": implemented_count,
                "contains_links": contains_count,
                "link_status": link_status
            }
            
    except Exception as e:
        print(f"查询错误: {e}")
        return None
    finally:
        driver.close()

if __name__ == "__main__":
    result = check_link_implementation()
    if result:
        print("\n=== 验证完成 ===")
    else:
        print("验证失败，请检查数据库连接")