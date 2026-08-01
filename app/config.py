"""应用配置"""
from pathlib import Path

# 项目根目录
BASE_DIR = Path(__file__).resolve().parent.parent

# 知识库文件存储目录
KNOWLEDGE_DIR = BASE_DIR / "knowledge"

# SQLite 数据库
DATABASE_URL = "sqlite+aiosqlite:///./knowledge.db"

# 同步数据库 URL（SQLAlchemy 同步操作用）
SYNC_DATABASE_URL = "sqlite:///./knowledge.db"

# 应用设置
APP_TITLE = "MK - 我的知识库"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = "一个简洁美观的个人知识管理系统"

# 支持的文档格式
SUPPORTED_EXTENSIONS = {".md", ".markdown"}
