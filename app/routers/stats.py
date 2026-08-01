"""统计信息路由"""
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Note, Category, Tag

router = APIRouter(prefix="/api/stats", tags=["统计"])


@router.get("")
def get_stats(db: Session = Depends(get_db)):
    """获取知识库统计信息"""
    total_notes = db.query(func.count(Note.id)).scalar() or 0
    total_categories = db.query(func.count(Category.id)).scalar() or 0
    total_tags = db.query(func.count(Tag.id)).scalar() or 0
    total_words = db.query(func.sum(Note.word_count)).scalar() or 0

    # 最近7天新增
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent_notes = (
        db.query(func.count(Note.id))
        .filter(Note.created_at >= week_ago)
        .scalar()
        or 0
    )

    # 各分类的笔记数
    category_stats = (
        db.query(Category.name, func.count(Note.id).label("count"))
        .outerjoin(Note, Note.category_id == Category.id)
        .group_by(Category.id)
        .order_by(func.count(Note.id).desc())
        .limit(10)
        .all()
    )

    return {
        "totalNotes": total_notes,
        "totalCategories": total_categories,
        "totalTags": total_tags,
        "totalWords": total_words,
        "recentNotes": recent_notes,
        "categoryStats": [
            {"name": name, "count": count} for name, count in category_stats
        ],
    }
