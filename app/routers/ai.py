"""AI 智能路由：RAG 问答 + 摘要"""
from typing import List, Optional

import jieba
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Note
from app.services.llm import chat, is_configured, load_config, save_config
from app.utils.file_utils import read_note, extract_title

router = APIRouter(prefix="/api/ai", tags=["AI 智能"])


class AIConfig(BaseModel):
    api_key: str = None
    base_url: str = None
    model: str = None
    max_context_notes: int = None


class QueryRequest(BaseModel):
    question: str
    max_notes: Optional[int] = None


class SummarizeRequest(BaseModel):
    note_id: int


@router.get("/config")
def get_config():
    """获取 AI 配置状态（不返回 api_key 明文）"""
    cfg = load_config()
    return {
        "configured": bool(cfg.get("api_key")),
        "hasApiKey": bool(cfg.get("api_key")),
        "baseUrl": cfg.get("base_url"),
        "model": cfg.get("model"),
        "maxContextNotes": cfg.get("max_context_notes"),
    }


@router.post("/config")
def set_config(data: AIConfig):
    """保存 AI 配置"""
    cfg = save_config(data.dict(exclude_none=True))
    return {
        "configured": bool(cfg.get("api_key")),
        "baseUrl": cfg.get("base_url"),
        "model": cfg.get("model"),
        "message": "配置已保存",
    }


def _tokenize(text: str) -> list:
    """中文分词，返回有意义的词"""
    words = [w.strip() for w in jieba.cut(text) if w.strip() and len(w.strip()) > 1]
    return words if words else [text.strip()]


def _search_relevant_notes(db, question: str, limit: int) -> list:
    """基于关键词召回相关笔记（RAG 的检索阶段）"""
    terms = _tokenize(question)
    if not terms:
        return []

    # 标题/描述关键词匹配（OR 逻辑，任一关键词命中即可）
    filters = []
    for term in terms:
        like = f"%{term}%"
        filters.append(Note.title.ilike(like) | Note.description.ilike(like))

    note_query = db.query(Note)
    if filters:
        note_query = note_query.filter(or_(*filters))
    notes = note_query.order_by(Note.updated_at.desc()).limit(limit).all()

    # 如果关键词召回不足，补充全文搜索
    if len(notes) < limit:
        from app.routers.search import _search_files
        file_hits = _search_files(terms[0])
        existing = {n.id for n in notes}
        for hit in file_hits[:limit]:
            if hit["id"] not in existing:
                note = db.query(Note).filter(Note.id == hit["id"]).first()
                if note:
                    notes.append(note)
                    existing.add(note.id)
            if len(notes) >= limit:
                break

    return notes[:limit]


def _build_context(notes: list, max_chars: int = 8000) -> str:
    """把召回笔记拼成上下文文本"""
    parts = []
    total = 0
    for n in notes:
        try:
            content, _ = read_note(n.file_path)
        except Exception:
            continue
        snippet = content[:max_chars - total]
        parts.append(f"【笔记《{n.title}》】\n{snippet}")
        total += len(snippet)
        if total >= max_chars:
            break
    return "\n\n---\n\n".join(parts)


@router.post("/query")
def ai_query(data: QueryRequest, db: Session = Depends(get_db)):
    """RAG 问答：检索知识库 + LLM 生成回答"""
    if not data.question.strip():
        raise HTTPException(status_code=400, detail="请输入问题")

    if not is_configured():
        raise HTTPException(status_code=400, detail="尚未配置 AI，请先到设置页填写 API Key")

    cfg = load_config()
    limit = data.max_notes or cfg.get("max_context_notes", 5)

    # 1. 检索
    notes = _search_relevant_notes(db, data.question, limit)
    if not notes:
        return {
            "answer": "在知识库中没有找到与这个问题相关的内容。可以换个问法，或先补充相关笔记。",
            "sources": [],
        }

    # 2. 构建上下文
    context = _build_context(notes)
    sources = [{
        "id": n.id,
        "title": n.title,
        "categoryName": n.category.name if n.category else None,
    } for n in notes]

    # 3. 生成
    system_prompt = (
        "你是一个个人知识库助手。请严格依据提供的知识库内容回答问题，"
        "不要编造知识库中不存在的信息。如果知识库内容不足以回答，"
        "请明确说明。回答使用中文，简洁有条理，可以引用笔记标题作为依据。"
    )
    user_prompt = (
        f"以下是我的知识库中的相关内容：\n\n{context}\n\n"
        f"我的问题是：{data.question}\n\n"
        f"请基于上述内容回答，尽量详细但不跑题。"
    )

    try:
        answer = chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ])
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"answer": answer, "sources": sources}


@router.post("/summarize")
def ai_summarize(data: SummarizeRequest, db: Session = Depends(get_db)):
    """AI 摘要：提炼笔记要点"""
    note = db.query(Note).filter(Note.id == data.note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    if not is_configured():
        raise HTTPException(status_code=400, detail="尚未配置 AI，请先到设置页填写 API Key")

    try:
        content, _ = read_note(note.file_path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="笔记文件已丢失")

    # 截断过长内容
    if len(content) > 12000:
        content = content[:12000] + "\n...(内容过长已截断)"

    system_prompt = "你是一个专业的笔记整理助手，擅长提炼核心内容。"
    user_prompt = (
        f"请为以下笔记生成一份简洁的中文摘要，包含：\n"
        f"1. 核心主题（一句话）\n"
        f"2. 主要要点（3-5 条，每条一句话）\n"
        f"3. 一句话总结\n\n"
        f"笔记标题：{note.title}\n\n"
        f"笔记内容：\n{content}"
    )

    try:
        summary = chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ], temperature=0.4)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"noteId": note.id, "title": note.title, "summary": summary}


class TranslateRequest(BaseModel):
    text: str
    target_lang: str = "中文"


@router.post("/translate")
def ai_translate(data: TranslateRequest):
    """AI 翻译外文段落"""
    if not data.text.strip():
        raise HTTPException(status_code=400, detail="请输入要翻译的内容")

    if not is_configured():
        raise HTTPException(status_code=400, detail="尚未配置 AI，请先到设置页填写 API Key")

    # 截断
    text = data.text.strip()
    if len(text) > 5000:
        text = text[:5000] + "..."

    system_prompt = "你是一位专业翻译，翻译准确、通顺、保留原意。"
    user_prompt = f"请将以下内容翻译成{data.target_lang}：\n\n{text}"

    try:
        translated = chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ], temperature=0.3)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"original": data.text, "translated": translated, "targetLang": data.target_lang}


class QuizRequest(BaseModel):
    note_id: int
    question_type: str = "choice"  # choice 选择题 / explain 名词解释 / short 简答题


@router.post("/quiz")
def ai_quiz(data: QuizRequest, db: Session = Depends(get_db)):
    """AI 自测：根据笔记内容生成题目"""
    note = db.query(Note).filter(Note.id == data.note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")

    if not is_configured():
        raise HTTPException(status_code=400, detail="尚未配置 AI，请先到设置页填写 API Key")

    try:
        content, _ = read_note(note.file_path)
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="笔记文件已丢失")

    if len(content) > 10000:
        content = content[:10000] + "\n...(内容过长已截断)"

    type_names = {
        "choice": (
            "选择题（每道 4 个选项 A/B/C/D。要求：3 个错误选项必须是有迷惑性的干扰项，"
            "看起来合理但其实是错误的，不能是明显瞎编的选项。每道题给出正确答案、解析，"
            "并标注每个干扰项错在哪里）"
        ),
        "judge": (
            "判断题（每道给出一个陈述，判断对错，并给出解析。要求：至少一半的判断题"
            "陈述是精心设计的错误表述，这些错误要常见、容易混淆，考查易错点）"
        ),
        "explain": (
            "名词解释（每道给出标准答案，并在答案后标注【易错点】：学生最容易答错、答漏"
            "或混淆的地方，指出常见错误理解）"
        ),
        "short": (
            "简答题（每道给出参考答案，并在答案后标注【答题要点】和【易错点】："
            "哪些是必须写出的得分点，哪些地方学生容易答偏）"
        ),
    }
    qtype = type_names.get(data.question_type, type_names["choice"])

    system_prompt = "你是一位严谨的出题老师，擅长设计有区分度的题目。特别注意：干扰项（错误选项）要有迷惑性，能真正考查学生的理解，而不是送分题。"
    user_prompt = (
        f"请根据以下笔记内容，出 5 道{qtype}，用于自测。\n\n"
        f"【格式要求（非常重要）】\n"
        f"1. 每道题先输出题干和选项，题目清晰编号。\n"
        f"2. 每道题的【答案、解析、干扰项分析、易错点】必须放在 HTML 折叠标签 <details> 里，"
        f"这样答案默认隐藏，用户点击才展开。格式如下：\n"
        f'   <details><summary>查看答案</summary>\n'
        f'   正确答案：...\n'
        f'   解析：...\n'
        f'   干扰项分析：...（选择题需逐项指出错因）\n'
        f'   </details>\n'
        f"3. 严格按照上述格式，不要把答案写在 <details> 外面。\n\n"
        f"笔记标题：{note.title}\n\n"
        f"笔记内容：\n{content}"
    )

    try:
        questions = chat([
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ], temperature=0.6)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))

    return {"noteId": note.id, "title": note.title, "questionType": data.question_type, "questions": questions}
