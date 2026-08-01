"""笔记历史版本管理"""
from app.models import Note, NoteVersion


def save_version(db, note, title: str, content: str):
    """保存当前内容为历史版本（内容无变化时不记录）"""
    last = (
        db.query(NoteVersion)
        .filter(NoteVersion.note_id == note.id)
        .order_by(NoteVersion.version_num.desc())
        .first()
    )
    if last and last.content == content and last.title == title:
        return None
    next_num = (last.version_num + 1) if last else 1
    version = NoteVersion(
        note_id=note.id,
        title=title,
        content=content,
        version_num=next_num,
    )
    db.add(version)
    return version
