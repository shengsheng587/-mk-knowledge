"""搜索路由"""
import re
from pathlib import Path

from fastapi import APIRouter, Depends, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Note, Tag, Category
from app.config import KNOWLEDGE_DIR

router = APIRouter(prefix="/api/search", tags=["搜索"])


def highlight_text(text: str, query: str, max_length: int = 200) -> str:
    """高亮搜索关键词，截取上下文"""
    if not text or not query:
        return text[:max_length] if text else ""

    # 找到匹配位置
    idx = text.lower().find(query.lower())
    if idx == -1:
        return text[:max_length]

    # 截取上下文
    start = max(0, idx - 60)
    end = min(len(text), idx + len(query) + 60)

    snippet = text[start:end].strip()
    if start > 0:
        snippet = "..." + snippet
    if end < len(text):
        snippet = snippet + "..."

    return snippet


@router.get("")
def search(
    q: str = Query(..., min_length=1),
    category_id: int = Query(None),
    tag: str = Query(None),
    db: Session = Depends(get_db),
):
    """全文搜索"""
    if not q.strip():
        return {"results": [], "query": q}

    query_terms = q.strip().split()
    results = []

    # 1. 数据库模糊搜索标题和描述
    like_patterns = [f"%{term}%" for term in query_terms]
    db_query = db.query(Note)

    # 标题搜索（AND 逻辑）
    for pattern in like_patterns:
        db_query = db_query.filter(Note.title.ilike(pattern))

    # 分类筛选
    if category_id:
        db_query = db_query.filter(Note.category_id == category_id)

    # 标签筛选
    if tag:
        db_query = db_query.join(Note.tags).filter(Tag.name == tag)

    db_results = db_query.order_by(Note.updated_at.desc()).limit(30).all()

    for note in db_results:
        results.append({
            "id": note.id,
            "title": note.title,
            "filePath": note.file_path,
            "description": note.description,
            "categoryName": note.category.name if note.category else None,
            "tags": [{"name": t.name, "color": t.color} for t in note.tags],
            "updatedAt": note.updated_at.isoformat() if note.updated_at else None,
            "matchType": "title",
            "snippet": highlight_text(note.description, q),
        })

    # 2. 文件系统全文搜索
    # 只搜索标题匹配不足时补充
    file_results = _search_files(q)
    existing_ids = {r["id"] for r in results}

    for fr in file_results:
        if fr["id"] not in existing_ids:
            results.append(fr)

    # 限制结果数量
    results = results[:50]

    return {"results": results, "query": q, "total": len(results)}


def _search_files(query: str) -> list:
    """搜索文件系统中的 Markdown 文件内容"""
    from app.utils.file_utils import read_note, render_markdown

    results = []
    query_lower = query.lower()

    # 从数据库获取所有笔记索引
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        all_notes = db.query(Note).all()

        for note in all_notes:
            try:
                content, metadata = read_note(note.file_path)
                content_lower = content.lower()

                # 检查是否包含搜索词
                if any(term.lower() in content_lower for term in query.split()):
                    snippet = highlight_text(content, query)
                    results.append({
                        "id": note.id,
                        "title": note.title,
                        "filePath": note.file_path,
                        "description": note.description,
                        "categoryName": note.category.name if note.category else None,
                        "tags": [{"name": t.name, "color": t.color} for t in note.tags],
                        "updatedAt": note.updated_at.isoformat() if note.updated_at else None,
                        "matchType": "content",
                        "snippet": snippet,
                    })
            except Exception:
                continue

    finally:
        db.close()

    return results


@router.get("/suggestions")
def search_suggestions(q: str = Query(..., min_length=1), db: Session = Depends(get_db)):
    """搜索建议（标题自动补全）"""
    notes = (
        db.query(Note)
        .filter(Note.title.ilike(f"%{q}%"))
        .order_by(Note.updated_at.desc())
        .limit(8)
        .all()
    )

    suggestions = []
    for note in notes:
        suggestions.append({
            "id": note.id,
            "title": note.title,
            "categoryName": note.category.name if note.category else None,
        })

    return {"suggestions": suggestions}


@router.get("/tags")
def search_tags(q: str = Query(""), db: Session = Depends(get_db)):
    """搜索标签"""
    query = db.query(Tag)
    if q:
        query = query.filter(Tag.name.ilike(f"%{q}%"))
    tags = query.order_by(Tag.name).all()

    result = []
    for tag in tags:
        count = len(tag.notes)
        result.append({
            "id": tag.id,
            "name": tag.name,
            "color": tag.color,
            "noteCount": count,
        })

    return {"tags": result}
