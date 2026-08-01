"""模板系统路由"""
from pathlib import Path

import frontmatter
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.config import BASE_DIR

router = APIRouter(prefix="/api/templates", tags=["模板"])

TEMPLATES_DIR = BASE_DIR / "templates"


def _ensure_dir():
    TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)


def _list_template_files():
    _ensure_dir()
    return sorted(TEMPLATES_DIR.glob("*.md"))


@router.get("")
def list_templates():
    """获取所有模板"""
    result = []
    for f in _list_template_files():
        with open(f, "r", encoding="utf-8") as fh:
            post = frontmatter.load(fh)
        name = f.stem
        result.append({
            "name": name,
            "description": post.metadata.get("description", ""),
            "tags": post.metadata.get("tags", []),
            "content": post.content,
            "size": f.stat().st_size,
        })
    return {"templates": result}


@router.get("/{name}")
def get_template(name: str):
    """获取单个模板内容"""
    template_file = TEMPLATES_DIR / f"{name}.md"
    if not template_file.exists():
        raise HTTPException(status_code=404, detail="模板不存在")
    with open(template_file, "r", encoding="utf-8") as f:
        post = frontmatter.load(f)
    return {
        "name": post.metadata.get("title", name),
        "description": post.metadata.get("description", ""),
        "tags": post.metadata.get("tags", []),
        "content": post.content,
    }


class TemplateCreate(BaseModel):
    name: str
    content: str
    description: str = ""


@router.post("")
def create_template(data: TemplateCreate):
    """创建模板"""
    _ensure_dir()
    name = data.name.strip().replace("/", "").replace("\\", "")
    if not name:
        raise HTTPException(status_code=400, detail="模板名不能为空")
    template_file = TEMPLATES_DIR / f"{name}.md"
    if template_file.exists():
        raise HTTPException(status_code=400, detail="模板已存在")

    meta = {"description": data.description, "title": name, "tags": []}
    post = frontmatter.Post(data.content, **meta)
    template_file.write_text(frontmatter.dumps(post), encoding="utf-8")
    return {"message": "创建成功", "name": name}


@router.delete("/{name}")
def delete_template(name: str):
    """删除模板"""
    template_file = TEMPLATES_DIR / f"{name}.md"
    if not template_file.exists():
        raise HTTPException(status_code=404, detail="模板不存在")
    template_file.unlink()
    return {"message": "删除成功", "name": name}
