"""图片 OCR 路由：提取图片中的文字（内置 RapidOCR 引擎，无需系统程序）"""
import io

from fastapi import APIRouter, File, HTTPException, UploadFile

router = APIRouter(prefix="/api/ocr", tags=["OCR"])

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".webp", ".tiff"}
MAX_SIZE = 20 * 1024 * 1024

# 全局 OCR 引擎（首次调用时加载模型，之后复用）
_ocr_engine = None


def _get_engine():
    global _ocr_engine
    if _ocr_engine is None:
        from rapidocr_onnxruntime import RapidOCR
        _ocr_engine = RapidOCR()
    return _ocr_engine


@router.get("/status")
def ocr_status():
    """检查 OCR 是否可用"""
    try:
        from rapidocr_onnxruntime import RapidOCR  # noqa
        return {"available": True}
    except Exception:
        return {"available": False}


@router.post("")
async def ocr_image(file: UploadFile = File(...)):
    """上传图片，识别其中的文字"""
    filename = (file.filename or "").lower()
    if not any(filename.endswith(ext) for ext in IMAGE_EXTENSIONS):
        raise HTTPException(status_code=400, detail="只支持图片文件（png/jpg/bmp/webp/tiff）")

    try:
        content = await file.read()
        if len(content) > MAX_SIZE:
            raise HTTPException(status_code=413, detail="图片过大，最大支持 20MB")

        engine = _get_engine()
        result, _ = engine(content)

        if not result:
            raise HTTPException(status_code=422, detail="未能识别出文字（图片可能不清晰或非文字内容）")

        # result: [[box, text, confidence], ...]
        lines = [str(item[1]) for item in result if len(item) >= 2 and item[1]]
        text = "\n".join(lines).strip()

        if not text:
            raise HTTPException(status_code=422, detail="未能识别出文字（图片可能不清晰或非文字内容）")

        return {
            "text": text,
            "filename": file.filename,
            "chars": len(text),
            "lines": len(lines),
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR 识别失败: {str(e)}")
