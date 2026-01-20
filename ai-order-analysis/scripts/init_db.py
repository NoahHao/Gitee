"""
数据库初始化脚本
"""
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.config import DATABASE_URL
from src.models import DatabaseManager


def init_database():
    """初始化数据库"""
    print("开始初始化数据库...")
    
    # 创建数据库管理器
    db_manager = DatabaseManager(DATABASE_URL)
    
    # 创建数据表
    db_manager.create_tables()
    
    print("✓ 数据库初始化完成")
    print(f"数据库路径: {DATABASE_URL}")


if __name__ == "__main__":
    init_database()
