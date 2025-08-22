import os
import json
import hashlib
from pathlib import Path
import re

def slugify(text):
    """将文本转换为URL友好的slug格式"""
    text = re.sub(r'[^\w\s-]', '', text).strip().lower()
    text = re.sub(r'[-\s]+', '-', text)
    return text

def parse_markdown_content(file_path):
    """解析Markdown文件内容，提取章节和wikilink引用"""
    sections = []
    references = []
    content_hash = hashlib.sha256()
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        
        current_section = None
        section_content = []

        for i, line in enumerate(lines):
            content_hash.update(line.encode('utf-8'))
            
            # 匹配二级及以上标题
            match = re.match(r"^\s*(#{2,})\s+(.*)$", line)
            if match:
                if current_section:
                    # 保存上一个章节
                    current_section['end_line'] = i
                    section_text = "".join(section_content)
                    current_section['hash'] = hashlib.sha256(section_text.encode('utf-8')).hexdigest()
                    sections.append(current_section)
                
                # 开始新章节
                title = match.group(2).strip()
                current_section = {
                    "slug": slugify(title),
                    "title": title,
                    "start_line": i + 1,
                    "end_line": len(lines) # 默认为文件末尾
                }
                section_content = [line]
            elif current_section:
                section_content.append(line)

            # 匹配wikilinks
            wikilink_matches = re.findall(r"\[\[([^\]]+)\]\]", line)
            for link in wikilink_matches:
                # 简单处理，只取文件名部分
                ref_path = link.split('|').split('#')
                if ref_path not in references:
                    references.append(ref_path)

        if current_section:
            # 保存最后一个章节
            section_text = "".join(section_content)
            current_section['hash'] = hashlib.sha256(section_text.encode('utf-8')).hexdigest()
            sections.append(current_section)

    except Exception:
        # 如果文件读取或解析失败，返回空列表
        pass

    return sections, references, content_hash.hexdigest()
 
 # --- 配置区 ---
 # 您需要扫描的项目文件夹
ACTIVE_DIRS = ["10完美流程原型" ]
# 您需要扫描的背景文件夹
STATIC_DIRS = []
# 您的项目唯一ID (用于数据库隔离)
PROJECT_ID = "cangqiong_system_v1"
# 输出文件名
OUTPUT_FILE = "sync_manifest.json"
# 忽略的文件/文件夹
IGNORE_PATTERNS = [".git", ".vscode", "node_modules", ".DS_Store", "__pycache__"]

def get_file_checksum(file_path):
    """计算文件的SHA256哈希值"""
    sha256_hash = hashlib.sha256()
    with open(file_path, "rb") as f:
        for byte_block in iter(lambda: f.read(4096), b""):
            sha256_hash.update(byte_block)
    return sha256_hash.hexdigest()

def is_ignored(path, root):
    """检查路径是否应该被忽略"""
    relative_path = path.relative_to(root)
    return any(part in IGNORE_PATTERNS for part in relative_path.parts)

def main():
    """主函数：扫描文件并生成 Sync Manifest"""
    manifest = {
        "project_id": PROJECT_ID,
        "engine_options": {
            "use_apoc": True,
            "batch_size": 1000,
            "enable_advisory_report": True,
            "enable_advisory_apply": False,
            "enable_semantic_linking": True
        },
        "files": []
    }

    all_dirs = { "active": ACTIVE_DIRS, "static": STATIC_DIRS }
    workspace_root = Path.cwd()

    for zone, dir_list in all_dirs.items():
        for dir_path_str in dir_list:
            dir_path = workspace_root / dir_path_str
            if not dir_path.is_dir():
                print(f"警告: 目录 '{dir_path_str}' 不存在，已跳过。")
                continue

            for root, _, files in os.walk(dir_path):
                root_path = Path(root)
                for filename in files:
                    if not filename.endswith(".md"):
                        continue

                    file_path = root_path / filename
                    if is_ignored(file_path, workspace_root):
                        continue
                        
                    try:
                        file_stat = file_path.stat()
                        # --- 新增：解析文件内容 ---
                        sections, references, content_checksum = parse_markdown_content(file_path)

                        file_info = {
                            "path": file_path.relative_to(workspace_root).as_posix(),
                            "checksum": content_checksum, # 使用内容哈希作为checksum
                            "mtime": int(file_stat.st_mtime * 1000),
                            "size": file_stat.st_size,
                            "zone": zone,
                            "sections": sections,
                            "references": references
                        }
                        manifest["files"].append(file_info)
                    except Exception as e:
                        print(f"错误: 处理文件 '{file_path}' 失败: {e}")


    # 获取脚本所在的目录
    script_dir = Path(__file__).parent
    output_path = script_dir / OUTPUT_FILE

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, ensure_ascii=False)

    print(f"成功生成 '{output_path}'，包含 {len(manifest['files'])} 个文件。")

if __name__ == "__main__":
    main()