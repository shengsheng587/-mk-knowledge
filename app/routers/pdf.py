"""PDF 解析路由：提取 PDF 文本生成笔记"""
from fastapi import APIRouter, File, HTTPException, UploadFile

router = APIRouter(prefix="/api/parse", tags=["PDF 解析"])

MAX_PDF_SIZE = 30 * 1024 * 1024  # 30MB


@router.post("/pdf")
async def parse_pdf(file: UploadFile = File(...)):
    """解析 PDF，提取全文文本"""
    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="只支持 PDF 文件")

    try:
        content = await file.read()
        if len(content) > MAX_PDF_SIZE:
            raise HTTPException(status_code=413, detail="PDF 过大，最大支持 30MB")
        if len(content) < 100:
            raise HTTPException(status_code=400, detail="PDF 文件为空或损坏")

        import fitz  # PyMuPDF

        doc = fitz.open(stream=content, filetype="pdf")
        total_pages = len(doc)

        if total_pages == 0:
            raise HTTPException(status_code=422, detail="PDF 没有任何页面")

        # 提取每页文本
        text_parts = []
        for page in doc:
            text = page.get_text("text")
            if text.strip():
                text_parts.append(text.strip())

        doc.close()

        full_text = "\n\n".join(text_parts)
        if not full_text.strip():
            raise HTTPException(
                status_code=422,
                detail="该 PDF 没有可提取的文本（可能是扫描版，需要 OCR 支持）",
            )

        # 文件名作为标题
        title = (file.filename or "untitled").rsplit(".", 1)[0]

        return {
            "title": title,
            "text": full_text,
            "pages": total_pages,
            "chars": len(full_text),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"PDF 解析失败: {str(e)}")
