"""数据库配置"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from app.config import SYNC_DATABASE_URL

engine = create_engine(
    SYNC_DATABASE_URL,
    connect_args={"check_same_thread": False},
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    """获取数据库会话（依赖注入）"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """初始化数据库，创建所有表"""
    Base.metadata.create_all(bind=engine)
    migrate_db()


def migrate_db():
    """自动迁移：给已存在的表补充缺失的列"""
    import sqlite3
    try:
        conn = sqlite3.connect("./knowledge.db")
        cur = conn.cursor()
        # 需要补充的列定义（表名 -> {列名: SQL 类型}）
        migrations = {
            "notes": {
                "source": "VARCHAR(500) DEFAULT ''",
                "source_type": "VARCHAR(20) DEFAULT ''",
                "review_status": "INTEGER DEFAULT 0",
                "review_date": "VARCHAR(20) DEFAULT ''",
            },
        }
        for table, columns in migrations.items():
            try:
                existing = [r[1] for r in cur.execute(f"PRAGMA table_info({table})")]
                for col, coltype in columns.items():
                    if col not in existing:
                        cur.execute(f"ALTER TABLE {table} ADD COLUMN {col} {coltype}")
                        print(f"  ✓ 迁移: {table}.{col} 已添加")
            except Exception:
                continue
        conn.commit()
        conn.close()
    except Exception:
        pass
