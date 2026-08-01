"""将 knowledge 目录中的 Markdown 文件同步到数据库索引"""
import sys
import os
from pathlib import Path

# Windows 编码兼容
if sys.platform == "win32" and hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# 添加项目根目录到 Python 路径
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.database import init_db, SessionLocal
from app.models import Note, Category
from app.utils.file_utils import (
    KNOWLEDGE_DIR, extract_title, extract_description,
    count_words, slugify,
)


def sync_all():
    """扫描 knowledge 目录，将文件同步到数据库"""
    init_db()
    db = SessionLocal()

    try:
        # 先获取所有已有的笔记索引
        existing_notes = {n.file_path: n for n in db.query(Note).all()}

        # 扫描所有 markdown 文件
        md_files = list(KNOWLEDGE_DIR.rglob("*.md"))
        synced = 0
        created = 0

        for md_file in md_files:
            rel_path = str(md_file.relative_to(KNOWLEDGE_DIR)).replace("\\", "/")

            # 读取文件
            with open(md_file, "r", encoding="utf-8") as f:
                content = f.read()

            title = extract_title(content)
            description = extract_description(content)
            word_count = count_words(content)

            # 确定分类
            category_path = md_file.parent.relative_to(KNOWLEDGE_DIR)
            category_id = None
            if str(category_path) != ".":
                # 查找对应的分类
                cat_slug = str(category_path).replace("\\", "/")
                category = db.query(Category).filter(Category.slug == cat_slug).first()
                if category:
                    category_id = category.id

            if rel_path in existing_notes:
                # 更新已有索引
                note = existing_notes[rel_path]
                note.title = title
                note.description = description
                note.word_count = word_count
                if category_id is not None:
                    note.category_id = category_id
                synced += 1
            else:
                # 创建新索引
                note = Note(
                    title=title,
                    file_path=rel_path,
                    description=description,
                    category_id=category_id,
                    word_count=word_count,
                )
                db.add(note)
                created += 1

        db.commit()
        total = db.query(Note).count()
        print("同步完成")
        print(f"  总笔记数: {total}")
        print(f"  新增: {created}")
        print(f"  更新: {synced}")

    finally:
        db.close()


if __name__ == "__main__":
    sync_all()
