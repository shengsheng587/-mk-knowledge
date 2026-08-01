"""错题管理路由"""
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Mistake

router = APIRouter(prefix="/api/mistakes", tags=["错题"])


def mistake_to_dict(m: Mistake) -> dict:
    return {
        "id": m.id,
        "title": m.title,
        "subject": m.subject,
        "question": m.question,
        "myAnswer": m.my_answer,
        "correctAnswer": m.correct_answer,
        "analysis": m.analysis,
        "reflection": m.reflection,
        "noteId": m.note_id,
        "createdAt": m.created_at.isoformat() if m.created_at else None,
        "updatedAt": m.updated_at.isoformat() if m.updated_at else None,
    }


class MistakeCreate(BaseModel):
    title: str
    subject: str = ""
    question: str = ""
    my_answer: str = ""
    correct_answer: str = ""
    analysis: str = ""
    reflection: str = ""
    note_id: int = None


class MistakeUpdate(BaseModel):
    title: str = None
    subject: str = None
    question: str = None
    my_answer: str = None
    correct_answer: str = None
    analysis: str = None
    reflection: str = None
    note_id: int = None


@router.get("")
def list_mistakes(
    subject: Optional[str] = None,
    db: Session = Depends(get_db),
):
    """获取错题列表（可按学科筛选）"""
    query = db.query(Mistake)
    if subject:
        query = query.filter(Mistake.subject == subject)
    mistakes = query.order_by(Mistake.updated_at.desc()).all()
    return {"mistakes": [mistake_to_dict(m) for m in mistakes], "total": len(mistakes)}


@router.get("/subjects")
def list_subjects(db: Session = Depends(get_db)):
    """获取所有学科分类"""
    subjects = (
        db.query(Mistake.subject, func.count(Mistake.id))
        .filter(Mistake.subject != "")
        .group_by(Mistake.subject)
        .order_by(func.count(Mistake.id).desc())
        .all()
    )
    return {"subjects": [{"name": s, "count": c} for s, c in subjects]}


@router.get("/stats")
def mistake_stats(db: Session = Depends(get_db)):
    """错题统计"""
    total = db.query(func.count(Mistake.id)).scalar() or 0
    return {"total": total}


@router.get("/{mistake_id}")
def get_mistake(mistake_id: int, db: Session = Depends(get_db)):
    mistake = db.query(Mistake).filter(Mistake.id == mistake_id).first()
    if not mistake:
        raise HTTPException(status_code=404, detail="错题不存在")
    return mistake_to_dict(mistake)


@router.post("")
def create_mistake(data: MistakeCreate, db: Session = Depends(get_db)):
    """创建错题"""
    if not data.title.strip():
        raise HTTPException(status_code=400, detail="标题不能为空")
    m = Mistake(
        title=data.title.strip(),
        subject=data.subject.strip(),
        question=data.question,
        my_answer=data.my_answer,
        correct_answer=data.correct_answer,
        analysis=data.analysis,
        reflection=data.reflection,
        note_id=data.note_id,
    )
    db.add(m)
    db.commit()
    db.refresh(m)
    return mistake_to_dict(m)


@router.put("/{mistake_id}")
def update_mistake(mistake_id: int, data: MistakeUpdate, db: Session = Depends(get_db)):
    """更新错题"""
    m = db.query(Mistake).filter(Mistake.id == mistake_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="错题不存在")

    updates = {
        "title": data.title, "subject": data.subject, "question": data.question,
        "my_answer": data.my_answer, "correct_answer": data.correct_answer,
        "analysis": data.analysis, "reflection": data.reflection, "note_id": data.note_id,
    }
    for field, value in updates.items():
        if value is not None:
            setattr(m, field, value)

    db.commit()
    db.refresh(m)
    return mistake_to_dict(m)


@router.delete("/{mistake_id}")
def delete_mistake(mistake_id: int, db: Session = Depends(get_db)):
    """删除错题"""
    m = db.query(Mistake).filter(Mistake.id == mistake_id).first()
    if not m:
        raise HTTPException(status_code=404, detail="错题不存在")
    db.delete(m)
    db.commit()
    return {"message": "删除成功"}
