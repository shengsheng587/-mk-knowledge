"""数据模型定义"""
from datetime import datetime

from sqlalchemy import (
    Column, Integer, String, Text, DateTime,
    ForeignKey, Table, UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


# 笔记-标签 多对多关联表
note_tag = Table(
    "note_tag",
    Base.metadata,
    Column("note_id", Integer, ForeignKey("notes.id", ondelete="CASCADE")),
    Column("tag_id", Integer, ForeignKey("tags.id", ondelete="CASCADE")),
)


class Category(Base):
    """分类（对应文件系统目录）"""
    __tablename__ = "categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(100), nullable=False)
    parent_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    children = relationship("Category", backref="parent", remote_side=[id],
                            order_by="Category.sort_order")
    notes = relationship("Note", back_populates="category", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("slug", "parent_id", name="uq_slug_parent"),
    )


class Tag(Base):
    """标签"""
    __tablename__ = "tags"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    color = Column(String(7), default="#6366f1")  # 标签颜色，十六进制
    created_at = Column(DateTime, default=datetime.utcnow)

    notes = relationship("Note", secondary=note_tag, back_populates="tags",
                         passive_deletes=True)


class NoteLink(Base):
    """笔记间双向链接（[[笔记名]]）"""
    __tablename__ = "note_links"

    id = Column(Integer, primary_key=True, index=True)
    source_id = Column(Integer, ForeignKey("notes.id", ondelete="CASCADE"), nullable=False)
    target_id = Column(Integer, ForeignKey("notes.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    source = relationship("Note", foreign_keys=[source_id])
    target = relationship("Note", foreign_keys=[target_id])


class NoteVersion(Base):
    """笔记历史版本"""
    __tablename__ = "note_versions"

    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(Integer, ForeignKey("notes.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), default="")
    content = Column(Text, default="")
    version_num = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)

    note = relationship("Note", back_populates="versions")


class Note(Base):
    """笔记"""
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    file_path = Column(String(500), unique=True, nullable=False)
    description = Column(String(500), default="")
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="SET NULL"), nullable=True)
    is_pinned = Column(Integer, default=0)
    word_count = Column(Integer, default=0)
    source = Column(String(500), default="")          # 资料溯源：来源
    source_type = Column(String(20), default="")      # 来源类型：book/course/link/other
    review_status = Column(Integer, default=0)        # 0=无 1=待复盘 2=已复盘
    review_date = Column(String(20), default="")      # 下次复习日期 YYYY-MM-DD
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    category = relationship("Category", back_populates="notes")
    tags = relationship("Tag", secondary=note_tag, back_populates="notes",
                        passive_deletes=True, order_by="Tag.name")
    out_links = relationship("NoteLink", foreign_keys=[NoteLink.source_id],
                             back_populates="source", cascade="all, delete-orphan")
    in_links = relationship("NoteLink", foreign_keys=[NoteLink.target_id],
                            back_populates="target", cascade="all, delete-orphan")
    versions = relationship("NoteVersion", back_populates="note",
                            order_by="NoteVersion.version_num.desc()",
                            cascade="all, delete-orphan")


class Flashcard(Base):
    """闪卡（间隔重复记忆卡片）"""
    __tablename__ = "flashcards"

    id = Column(Integer, primary_key=True, index=True)
    note_id = Column(Integer, ForeignKey("notes.id", ondelete="CASCADE"), nullable=True)
    front = Column(Text, nullable=False)  # 问题
    back = Column(Text, nullable=False)   # 答案
    ease_factor = Column(Integer, default=250)  # 简易度，百分制（250 = 2.5）
    interval_days = Column(Integer, default=0)  # 当前间隔
    repetitions = Column(Integer, default=0)    # 连续答对次数
    due_date = Column(String(20), default="")   # 下次复习日期 YYYY-MM-DD
    created_at = Column(DateTime, default=datetime.utcnow)


class Mistake(Base):
    """错题"""
    __tablename__ = "mistakes"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    subject = Column(String(50), default="")    # 学科
    question = Column(Text, default="")         # 题干
    my_answer = Column(Text, default="")        # 错误答案
    correct_answer = Column(Text, default="")   # 正确答案
    analysis = Column(Text, default="")         # 错误原因分析
    reflection = Column(Text, default="")       # 反思改进
    note_id = Column(Integer, ForeignKey("notes.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
