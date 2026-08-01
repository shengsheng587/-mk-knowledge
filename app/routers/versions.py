"""笔记历史版本路由"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Note, NoteVersion
from app.utils.file_utils import write_note
from app.utils.versions import save_version

router = APIRouter(prefix="/api", tags=["历史版本"])


def version_to_dict(v: NoteVersion) -> dict:
    return {
        "id": v.id,
        "noteId": v.note_id,
        "title": v.title,
        "versionNum": v.version_num,
        "content": v.content,
        "createdAt": v.created_at.isoformat() if v.created_at else None,
    }


@router.get("/notes/{note_id}/versions")
def list_versions(note_id: int, db: Session = Depends(get_db)):
    """获取笔记的历史版本列表（不含全文，只含元信息）"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    versions = (
        db.query(NoteVersion)
        .filter(NoteVersion.note_id == note_id)
        .order_by(NoteVersion.version_num.desc())
        .all()
    )
    return {"versions": [version_to_dict(v) for v in versions]}


@router.get("/versions/{version_id}")
def get_version(version_id: int, db: Session = Depends(get_db)):
    """获取单个版本详情（含全文）"""
    version = db.query(NoteVersion).filter(NoteVersion.id == version_id).first()
    if not version:
        raise HTTPException(status_code=404, detail="版本不存在")
    return version_to_dict(version)


@router.post("/versions/{version_id}/restore")
def restore_version(version_id: int, db: Session = Depends(get_db)):
    """恢复历史版本"""
    version = db.query(NoteVersion).filter(NoteVersion.id == version_id).first()
    if not version:
        raise HTTPException(status_code=404, detail="版本不存在")

    note = db.query(Note).filter(Note.id == version.note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    # 先保存当前内容为版本（防止恢复后丢失）
    try:
        from app.utils.file_utils import read_note
        current_content, _ = read_note(note.file_path)
        save_version(db, note, note.title, current_content)
    except Exception:
        pass

    # 恢复版本内容到文件和数据库
    write_note(note.file_path, version.content, {"title": version.title, "updated": "restored"})
    note.title = version.title
    note.description = ""
    from app.utils.file_utils import extract_description, count_words
    note.description = extract_description(version.content)
    note.word_count = count_words(version.content)

    # 重新解析双链
    from app.utils.links import update_note_links
    update_note_links(db, note, version.content)

    db.commit()
    db.refresh(note)

    return {"message": "已恢复到历史版本", "noteId": note.id}
