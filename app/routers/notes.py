"""笔记路由"""
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Category, Note, Tag, note_tag
from app.utils.file_utils import (
    count_words, delete_note, ensure_knowledge_dir,
    extract_description, extract_title, read_note,
    render_markdown, rename_note, slugify, write_note,
)
from app.utils.links import get_backlinks, get_outlinks, update_note_links

from app.config import KNOWLEDGE_DIR

router = APIRouter(prefix="/api/notes", tags=["笔记"])


def note_to_dict(note: Note) -> dict:
    """将 Note 对象转为字典"""
    return {
        "id": note.id,
        "title": note.title,
        "filePath": note.file_path,
        "description": note.description,
        "isPinned": note.is_pinned,
        "wordCount": note.word_count,
        "categoryId": note.category_id,
        "categoryName": note.category.name if note.category else None,
        "tags": [{"id": t.id, "name": t.name, "color": t.color} for t in note.tags],
        "source": note.source or "",
        "sourceType": note.source_type or "",
        "reviewStatus": note.review_status or 0,
        "reviewDate": note.review_date or "",
        "createdAt": note.created_at.isoformat() if note.created_at else None,
        "updatedAt": note.updated_at.isoformat() if note.updated_at else None,
    }


def parse_tags_from_content(content: str) -> list:
    """从 Markdown 内容中提取标签（#tag 格式）"""
    tags = re.findall(r'(?<!\w)#([一-龥\w-]+)', content)
    return list(set(tags))


@router.get("")
def list_notes(
    category_id: Optional[int] = Query(None),
    tag: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    sort: str = Query("updated"),
    review: Optional[int] = Query(None),
    db: Session = Depends(get_db),
):
    """获取笔记列表，支持筛选和搜索"""
    query = db.query(Note)

    if category_id:
        query = query.filter(Note.category_id == category_id)

    if tag:
        query = query.join(Note.tags).filter(Tag.name == tag)

    if search:
        like_pattern = f"%{search}%"
        query = query.filter(
            Note.title.ilike(like_pattern) | Note.description.ilike(like_pattern)
        )

    if review is not None:
        query = query.filter(Note.review_status == review)

    if sort == "created":
        query = query.order_by(Note.created_at.desc())
    elif sort == "title":
        query = query.order_by(Note.title)
    else:
        query = query.order_by(Note.is_pinned.desc(), Note.updated_at.desc())

    notes = query.all()
    return {"notes": [note_to_dict(n) for n in notes], "total": len(notes)}


@router.get("/recent")
def get_recent_notes(limit: int = Query(5), db: Session = Depends(get_db)):
    """获取最近更新的笔记"""
    notes = (
        db.query(Note)
        .order_by(Note.updated_at.desc())
        .limit(limit)
        .all()
    )
    return {"notes": [note_to_dict(n) for n in notes]}


@router.get("/pinned")
def get_pinned_notes(db: Session = Depends(get_db)):
    """获取置顶笔记"""
    notes = (
        db.query(Note)
        .filter(Note.is_pinned == 1)
        .order_by(Note.updated_at.desc())
        .all()
    )
    return {"notes": [note_to_dict(n) for n in notes]}


@router.get("/{note_id}")
def get_note(note_id: int, db: Session = Depends(get_db)):
    """获取单篇笔记（含内容）"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    try:
        content, metadata = read_note(note.file_path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="笔记文件已丢失")

    html = render_markdown(content)

    # 双向链接：出链 + 反向链接
    backlinks = get_backlinks(db, note.id)
    outlinks = get_outlinks(db, note.id)

    def link_to_dict(n):
        return {"id": n.id, "title": n.title,
                "categoryName": n.category.name if n.category else None,
                "updatedAt": n.updated_at.isoformat() if n.updated_at else None}

    return {
        **note_to_dict(note),
        "content": content,
        "contentHtml": html,
        "metadata": metadata,
        "backlinks": [link_to_dict(n) for n in backlinks],
        "outlinks": [link_to_dict(n) for n in outlinks],
    }


@router.post("")
def create_note(
    title: str = Form(...),
    content: str = Form(""),
    category_id: Optional[int] = Form(None),
    tags: Optional[str] = Form(None),  # 逗号分隔
    description: Optional[str] = Form(None),
    source: Optional[str] = Form(None),
    source_type: Optional[str] = Form(None),
    review_status: Optional[int] = Form(None),
    review_date: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """创建新笔记"""
    ensure_knowledge_dir()

    # 确定文件路径
    cat_path = ""
    if category_id:
        category = db.query(Category).filter(Category.id == category_id).first()
        if category:
            cat_path = category.slug

    file_slug = slugify(title)
    file_name = f"{file_slug}.md"
    if cat_path:
        file_path = f"{cat_path}/{file_name}"
    else:
        file_path = file_name

    # 处理重名
    counter = 1
    while (KNOWLEDGE_DIR / file_path).exists():
        file_name = f"{file_slug}-{counter}.md"
        if cat_path:
            file_path = f"{cat_path}/{file_name}"
        else:
            file_path = file_name
        counter += 1

    # 自动提取标题和描述
    if not title:
        title = extract_title(content)
    if not description:
        description = extract_description(content)

    word_count = count_words(content)

    # 写文件
    metadata = {"title": title, "created": datetime.now().isoformat()}
    write_note(file_path, content, metadata)

    # 创建数据库记录
    note = Note(
        title=title,
        file_path=file_path,
        description=description,
        category_id=category_id,
        word_count=word_count,
        source=source or "",
        source_type=source_type or "",
        review_status=review_status or 0,
        review_date=review_date or "",
    )
    db.add(note)
    db.flush()

    # 处理标签
    tag_list = db.query(Tag).all()
    tag_names = {t.name: t for t in tag_list}
    content_tags = parse_tags_from_content(content)

    if tags:
        content_tags.extend([t.strip() for t in tags.split(",") if t.strip()])

    for tag_name in set(content_tags):
        if tag_name in tag_names:
            tag_obj = tag_names[tag_name]
        else:
            tag_obj = Tag(name=tag_name)
            db.add(tag_obj)
            tag_names[tag_name] = tag_obj
        if tag_obj not in note.tags:
            note.tags.append(tag_obj)

    # 更新双向链接关系
    update_note_links(db, note, content)

    db.commit()
    db.refresh(note)

    return note_to_dict(note)


@router.put("/{note_id}")
def update_note(
    note_id: int,
    title: Optional[str] = Form(None),
    content: Optional[str] = Form(None),
    category_id: Optional[int] = Form(None),
    tags: Optional[str] = Form(None),
    description: Optional[str] = Form(None),
    is_pinned: Optional[bool] = Form(None),
    source: Optional[str] = Form(None),
    source_type: Optional[str] = Form(None),
    review_status: Optional[int] = Form(None),
    review_date: Optional[str] = Form(None),
    db: Session = Depends(get_db),
):
    """更新笔记"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    # 读取当前内容
    try:
        current_content, current_meta = read_note(note.file_path)
    except FileNotFoundError:
        current_content = ""
        current_meta = {}

    new_content = content if content is not None else current_content
    new_title = title if title is not None else note.title

    # 保存历史版本（更新前的内容）
    from app.utils.versions import save_version
    save_version(db, note, note.title, current_content)

    # 更新文件
    metadata = {**current_meta, "title": new_title,
                "updated": datetime.now().isoformat()}
    write_note(note.file_path, new_content, metadata)

    # 更新数据库
    if title is not None:
        note.title = title
    if content is not None:
        note.description = extract_description(new_content)
        note.word_count = count_words(new_content)
    if description is not None:
        note.description = description
    if category_id is not None:
        note.category_id = category_id if category_id > 0 else None
    if is_pinned is not None:
        note.is_pinned = 1 if is_pinned else 0
    if source is not None:
        note.source = source
    if source_type is not None:
        note.source_type = source_type
    if review_status is not None:
        note.review_status = review_status
    if review_date is not None:
        note.review_date = review_date or ""
    note.updated_at = datetime.utcnow()

    # 更新标签
    if tags is not None:
        tag_names_map = {t.name: t for t in db.query(Tag).all()}
        content_tags = parse_tags_from_content(new_content)
        content_tags.extend([t.strip() for t in tags.split(",") if t.strip()])

        note.tags = []  # 清除旧标签
        for tag_name in set(content_tags):
            if tag_name in tag_names_map:
                tag_obj = tag_names_map[tag_name]
            else:
                tag_obj = Tag(name=tag_name)
                db.add(tag_obj)
                tag_names_map[tag_name] = tag_obj
            note.tags.append(tag_obj)

    # 更新双向链接关系
    update_note_links(db, note, new_content)

    db.commit()
    db.refresh(note)

    return note_to_dict(note)


@router.delete("/{note_id}")
def delete_note_api(note_id: int, db: Session = Depends(get_db)):
    """删除笔记"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    # 删除文件
    delete_note(note.file_path)

    # 删除数据库记录
    db.delete(note)
    db.commit()

    return {"message": "删除成功", "id": note_id}


@router.put("/{note_id}/move")
def move_note(
    note_id: int,
    new_category_id: Optional[int] = Form(None),
    new_title: str = Form(None),
    db: Session = Depends(get_db),
):
    """移动/重命名笔记"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    # 确定新路径
    old_path = note.file_path
    new_slug = slugify(new_title or note.title)
    cat_path = ""

    if new_category_id:
        category = db.query(Category).filter(Category.id == new_category_id).first()
        if category:
            cat_path = category.slug

    new_file_name = f"{new_slug}.md"
    new_path = f"{cat_path}/{new_file_name}" if cat_path else new_file_name

    # 处理重名
    counter = 1
    while (KNOWLEDGE_DIR / new_path).exists() and new_path != old_path:
        new_file_name = f"{new_slug}-{counter}.md"
        new_path = f"{cat_path}/{new_file_name}" if cat_path else new_file_name
        counter += 1

    if new_path != old_path:
        rename_note(old_path, new_path)
        note.file_path = new_path

    if new_title:
        note.title = new_title
    if new_category_id is not None:
        note.category_id = new_category_id if new_category_id > 0 else None
    note.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(note)

    return note_to_dict(note)


@router.post("/{note_id}/pin")
def toggle_pin(note_id: int, db: Session = Depends(get_db)):
    """切换笔记置顶状态"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    note.is_pinned = 0 if note.is_pinned else 1
    db.commit()
    db.refresh(note)

    return {"isPinned": note.is_pinned}
