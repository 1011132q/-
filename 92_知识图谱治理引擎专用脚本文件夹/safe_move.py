import os
import shutil
import sys

def safe_move_file():
    """
    使用 Python 的 shutil.move 来安全地移动包含特殊字符的文件。
    """
    # 使用从 list_files 确认的精确相对路径
    source_path = os.path.join("10完美流程原型", "01_守护者与解构师双核", "思想之翼”知识库YAML化工程任务书.md")
    destination_path = os.path.join("10完美流程原型", "00_苍穹设计蓝图", "03_技术实现_规格书", "system_services")

    try:
        print(f"准备移动文件...")
        print(f"  源: {source_path}")
        print(f"  目标: {destination_path}")

        if not os.path.exists(source_path):
            print(f"\n错误: 源文件不存在于 '{source_path}'", file=sys.stderr)
            sys.exit(1)
            
        if not os.path.isdir(destination_path):
            print(f"\n错误: 目标目录不存在于 '{destination_path}'", file=sys.stderr)
            sys.exit(1)

        shutil.move(source_path, destination_path)
        
        print("\n文件移动成功！")

    except Exception as e:
        print(f"\n执行安全移动失败: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    safe_move_file()