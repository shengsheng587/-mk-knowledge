"""知识图谱数据路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Note, NoteLink

router = APIRouter(prefix="/api/graph", tags=["知识图谱"])


@router.get("")
def get_graph(db: Session = Depends(get_db)):
    """获取全量知识图谱数据（节点 + 边）"""
    notes = db.query(Note).all()
    links = db.query(NoteLink).all()

    # 节点
    nodes = []
    for n in notes:
        nodes.append({
            "id": n.id,
            "title": n.title,
            "categoryName": n.category.name if n.category else None,
            "wordCount": n.word_count,
        })

    # 边（去重）
    seen = set()
    edges = []
    for l in links:
        key = tuple(sorted((l.source_id, l.target_id)))
        if key not in seen:
            seen.add(key)
            edges.append({"from": l.source_id, "to": l.target_id})

    # 统计孤立节点数
    linked_ids = set()
    for e in edges:
        linked_ids.add(e["from"])
        linked_ids.add(e["to"])

    return {
        "nodes": nodes,
        "edges": edges,
        "total": len(nodes),
        "linked": len(linked_ids),
        "isolated": len(nodes) - len(linked_ids),
    }


@router.get("/note/{note_id}")
def get_note_neighborhood(note_id: int, db: Session = Depends(get_db)):
    """获取单个笔记的相邻节点（1 度邻居），用于聚焦视图"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    # 直接相连的笔记
    out_ids = {l.target_id for l in note.out_links}
    in_ids = {l.source_id for l in note.in_links}
    neighbor_ids = (out_ids | in_ids) - {note_id}

    nodes = [{
        "id": note.id, "title": note.title,
        "categoryName": note.category.name if note.category else None,
        "isCenter": True,
    }]

    for nid in neighbor_ids:
        neighbor = db.query(Note).filter(Note.id == nid).first()
        if neighbor:
            nodes.append({
                "id": neighbor.id, "title": neighbor.title,
                "categoryName": neighbor.category.name if neighbor.category else None,
                "isCenter": False,
            })

    edges = []
    for nid in neighbor_ids:
        edges.append({"from": note_id, "to": nid})

    return {"nodes": nodes, "edges": edges}
