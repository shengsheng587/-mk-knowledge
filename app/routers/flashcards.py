"""闪卡间隔重复路由（SM-2 算法）"""
import re
from datetime import date, timedelta

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Flashcard, Note
from app.utils.file_utils import read_note

router = APIRouter(prefix="/api/cards", tags=["闪卡"])


def card_to_dict(card: Flashcard) -> dict:
    return {
        "id": card.id,
        "noteId": card.note_id,
        "noteTitle": None,
        "front": card.front,
        "back": card.back,
        "easeFactor": card.ease_factor,
        "intervalDays": card.interval_days,
        "repetitions": card.repetitions,
        "dueDate": card.due_date,
        "createdAt": card.created_at.isoformat() if card.created_at else None,
    }


def apply_sm2(card: Flashcard, quality: int):
    """SM-2 间隔重复算法"""
    if quality < 3:  # 忘记
        card.repetitions = 0
        card.interval_days = 1
        card.ease_factor = max(130, card.ease_factor - 20)
    else:  # 答对
        card.repetitions += 1
        if card.repetitions == 1:
            card.interval_days = 1
        elif card.repetitions == 2:
            card.interval_days = 6
        else:
            card.interval_days = round(card.interval_days * card.ease_factor / 100)
        if quality >= 5:
            card.ease_factor = min(250, card.ease_factor + 10)
    card.due_date = (date.today() + timedelta(days=card.interval_days)).isoformat()


class CardCreate(BaseModel):
    front: str
    back: str
    note_id: int = None


class ReviewRequest(BaseModel):
    quality: int  # 0-5


@router.get("")
def list_cards(
    note_id: int = None,
    due: bool = False,
    db: Session = Depends(get_db),
):
    """获取卡片列表（可筛选）"""
    query = db.query(Flashcard)
    if note_id:
        query = query.filter(Flashcard.note_id == note_id)
    if due:
        today = date.today().isoformat()
        query = query.filter(Flashcard.due_date <= today)

    cards = query.order_by(Flashcard.due_date).all()
    result = []
    for c in cards:
        d = card_to_dict(c)
        if c.note_id:
            note = db.query(Note).filter(Note.id == c.note_id).first()
            d["noteTitle"] = note.title if note else None
        result.append(d)
    return {"cards": result, "total": len(result), "today": date.today().isoformat()}


@router.get("/due")
def due_cards(db: Session = Depends(get_db)):
    """今日待复习卡片"""
    today = date.today().isoformat()
    cards = (
        db.query(Flashcard)
        .filter(Flashcard.due_date <= today)
        .order_by(Flashcard.due_date)
        .all()
    )
    result = []
    for c in cards:
        d = card_to_dict(c)
        if c.note_id:
            note = db.query(Note).filter(Note.id == c.note_id).first()
            d["noteTitle"] = note.title if note else None
        result.append(d)
    return {"cards": result, "total": len(result)}


@router.get("/stats")
def card_stats(db: Session = Depends(get_db)):
    """闪卡统计"""
    from sqlalchemy import func
    today = date.today().isoformat()
    total = db.query(func.count(Flashcard.id)).scalar() or 0
    due = db.query(func.count(Flashcard.id)).filter(Flashcard.due_date <= today).scalar() or 0
    return {"total": total, "due": due, "today": today}


@router.post("")
def create_card(data: CardCreate, db: Session = Depends(get_db)):
    """创建闪卡"""
    if not data.front.strip() or not data.back.strip():
        raise HTTPException(status_code=400, detail="问题和答案不能为空")
    card = Flashcard(
        note_id=data.note_id,
        front=data.front.strip(),
        back=data.back.strip(),
        due_date=date.today().isoformat(),  # 新卡今天即可复习
    )
    db.add(card)
    db.commit()
    db.refresh(card)
    return card_to_dict(card)


@router.post("/extract")
def extract_cards(note_id: int, db: Session = Depends(get_db)):
    """从笔记内容提取闪卡（Q:: 问题 A:: 答案 格式）"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    try:
        content, _ = read_note(note.file_path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="笔记文件已丢失")

    # 解析 Q:: ... A:: ... 格式
    pattern = r'Q::\s*(.+?)(?:\n|$)(?:\s*A::\s*(.+?)(?:\n\n|\n###|\n---|$))'
    matches = re.findall(pattern, content, re.DOTALL)

    created = []
    existing_pairs = {
        (c.front.strip(), c.back.strip())
        for c in db.query(Flashcard).filter(Flashcard.note_id == note_id).all()
    }

    for front, back in matches:
        front = front.strip().replace("\n", " ")
        back = back.strip().replace("\n", " ")
        if front and back and (front, back) not in existing_pairs:
            card = Flashcard(note_id=note_id, front=front, back=back,
                             due_date=date.today().isoformat())
            db.add(card)
            created.append(card_to_dict(card))

    db.commit()
    return {"created": created, "total": len(created)}


@router.post("/{card_id}/review")
def review_card(card_id: int, data: ReviewRequest, db: Session = Depends(get_db)):
    """复习打分（quality 0-5）"""
    if data.quality < 0 or data.quality > 5:
        raise HTTPException(status_code=400, detail="评分范围为 0-5")
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="卡片不存在")

    apply_sm2(card, data.quality)
    db.commit()
    db.refresh(card)
    return card_to_dict(card)


@router.delete("/{card_id}")
def delete_card(card_id: int, db: Session = Depends(get_db)):
    """删除卡片"""
    card = db.query(Flashcard).filter(Flashcard.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="卡片不存在")
    db.delete(card)
    db.commit()
    return {"message": "删除成功"}
