"""分类/目录路由"""
from pathlib import Path
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.database import get_db
from app.models import Category, Note
from app.config import KNOWLEDGE_DIR
from app.utils.file_utils import slugify

router = APIRouter(prefix="/api/categories", tags=["分类"])


def category_to_dict(cat: Category) -> dict:
    """分类对象转字典"""
    note_count = len(cat.notes) if hasattr(cat, 'notes') else 0
    return {
        "id": cat.id,
        "name": cat.name,
        "slug": cat.slug,
        "parentId": cat.parent_id,
        "sortOrder": cat.sort_order,
        "noteCount": note_count,
        "createdAt": cat.created_at.isoformat() if cat.created_at else None,
    }


def build_category_tree(categories: list, parent_id=None) -> list:
    """递归构建分类树"""
    tree = []
    for cat in categories:
        if cat.parent_id == parent_id:
            children = build_category_tree(categories, cat.id)
            node = category_to_dict(cat)
            node["children"] = children
            node["noteCount"] = len(cat.notes) + sum(
                c["noteCount"] for c in children
            )
            tree.append(node)
    return sorted(tree, key=lambda x: x["sortOrder"])


@router.get("")
def list_categories(db: Session = Depends(get_db)):
    """获取全部分类（树形结构）"""
    categories = db.query(Category).order_by(Category.sort_order).all()
    tree = build_category_tree(categories)
    return {"categories": tree}


@router.get("/flat")
def list_categories_flat(db: Session = Depends(get_db)):
    """获取全部分类（扁平列表）"""
    categories = db.query(Category).order_by(Category.sort_order).all()
    return {"categories": [category_to_dict(c) for c in categories]}


class CategoryCreate(BaseModel):
    name: str
    parent_id: int = None


@router.post("")
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    """创建分类"""
    slug = slugify(data.name)

    # 检查同层级下是否有重名
    existing = db.query(Category).filter(
        Category.slug == slug,
        Category.parent_id == data.parent_id,
    ).first()

    if existing:
        slug = f"{slug}-{int(datetime.utcnow().timestamp())}"

    cat = Category(
        name=data.name,
        slug=slug,
        parent_id=data.parent_id,
    )
    db.add(cat)
    db.commit()
    db.refresh(cat)

    # 创建对应目录
    cat_path = KNOWLEDGE_DIR / slug
    if data.parent_id:
        parent = db.query(Category).filter(Category.id == data.parent_id).first()
        if parent:
            cat_path = KNOWLEDGE_DIR / parent.slug / slug

    cat_path.mkdir(parents=True, exist_ok=True)

    return category_to_dict(cat)


class CategoryUpdate(BaseModel):
    name: str = None
    parent_id: int = None


@router.put("/{category_id}")
def update_category(category_id: int, data: CategoryUpdate, db: Session = Depends(get_db)):
    """更新分类"""
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")

    if data.name:
        old_slug = cat.slug
        new_slug = slugify(data.name)
        cat.name = data.name
        cat.slug = new_slug

        # 重命名目录
        old_path = KNOWLEDGE_DIR / old_slug
        new_path = KNOWLEDGE_DIR / new_slug
        if old_path.exists():
            old_path.rename(new_path)

    if data.parent_id is not None:
        cat.parent_id = data.parent_id if data.parent_id > 0 else None

    db.commit()
    db.refresh(cat)

    return category_to_dict(cat)


@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    """删除分类"""
    cat = db.query(Category).filter(Category.id == category_id).first()
    if not cat:
        raise HTTPException(status_code=404, detail="分类不存在")

    # 检查是否有笔记
    notes_count = db.query(Note).filter(Note.category_id == category_id).count()
    if notes_count > 0:
        # 将笔记移出分类
        db.query(Note).filter(Note.category_id == category_id).update(
            {Note.category_id: None}
        )

    # 删除子分类
    children = db.query(Category).filter(Category.parent_id == category_id).all()
    for child in children:
        child.parent_id = None

    # 删除目录（如果为空）
    cat_path = KNOWLEDGE_DIR / cat.slug
    if cat_path.exists() and not list(cat_path.iterdir()):
        cat_path.rmdir()

    db.delete(cat)
    db.commit()

    return {"message": "删除成功"}
