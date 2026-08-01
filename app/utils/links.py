"""双向链接（[[笔记名]]）解析与管理"""
import re

from app.models import Note, NoteLink


def parse_wikilinks(content: str) -> list:
    """解析 [[笔记名]] 或 [[笔记名#区块]] 链接，返回去重后的笔记名列表"""
    if not content:
        return []
    names = re.findall(r'\[\[(.+?)\]\]', content)
    # 提取 # 前的笔记名（支持块级引用 [[笔记名#区块]]）
    clean = [n.split('#')[0].strip() for n in names]
    return list(dict.fromkeys(n for n in clean if n))


def find_target_note(db, name: str):
    """按标题查找目标笔记（精确匹配优先，模糊匹配兜底）"""
    note = db.query(Note).filter(Note.title == name).first()
    if note:
        return note
    # 模糊匹配（包含关系），取第一条
    return db.query(Note).filter(Note.title.contains(name)).first()


def update_note_links(db, note, content: str):
    """保存笔记时更新链接关系"""
    target_names = parse_wikilinks(content)

    targets = []
    for name in target_names:
        target = find_target_note(db, name)
        if target and target.id != note.id and target not in targets:
            targets.append(target)

    # 删除旧的出链
    db.query(NoteLink).filter(NoteLink.source_id == note.id).delete(synchronize_session=False)

    # 建立新的出链
    for target in targets:
        exists = db.query(NoteLink).filter(
            NoteLink.source_id == note.id,
            NoteLink.target_id == target.id,
        ).first()
        if not exists:
            db.add(NoteLink(source_id=note.id, target_id=target.id))


def get_backlinks(db, note_id: int):
    """获取引用该笔记的所有笔记（反向链接）"""
    links = db.query(NoteLink).filter(NoteLink.target_id == note_id).all()
    return [l.source for l in links if l.source]


def get_outlinks(db, note_id: int):
    """获取该笔记引用的所有笔记（出链）"""
    links = db.query(NoteLink).filter(NoteLink.source_id == note_id).all()
    return [l.target for l in links if l.target]
