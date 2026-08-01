"""文件上传路由（图片 + 附件）"""
import os
import time
import uuid
from pathlib import Path
from typing import List

from fastapi import APIRouter, File, HTTPException, UploadFile

from app.config import KNOWLEDGE_DIR

router = APIRouter(prefix="/api", tags=["上传"])

# 允许的图片类型
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".bmp", ".ico"}
# 允许的附件类型
FILE_EXTENSIONS = IMAGE_EXTENSIONS | {
    ".pdf", ".txt", ".doc", ".docx", ".xls", ".xlsx",
    ".ppt", ".pptx", ".epub", ".md", ".zip", ".rar",
    ".mp3", ".mp4", ".json", ".csv",
}

# 上传存储目录（通过 /files/assets 访问）
ASSETS_DIR = KNOWLEDGE_DIR / "assets"


def _safe_filename(filename: str) -> str:
    """清理文件名，保留原始文件名防止路径穿越"""
    filename = filename.replace("\\", "/").split("/")[-1]
    # 去除危险字符
    filename = "".join(c for c in filename if c not in '<>:"/\\|?*')
    return filename or "file"


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """上传文件，返回可访问的 URL"""
    # 确保目录存在
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    # 校验文件类型
    original_name = _safe_filename(file.filename or "file")
    ext = Path(original_name).suffix.lower()
    if ext not in FILE_EXTENSIONS:
        raise HTTPException(status_code=415, detail=f"不支持的文件类型: {ext}")

    # 生成唯一文件名（保留原扩展名）
    unique_name = f"{int(time.time() * 1000)}-{uuid.uuid4().hex[:8]}{ext}"

    # 读取并写入
    try:
        content = await file.read()
        # 限制大小：50MB
        if len(content) > 50 * 1024 * 1024:
            raise HTTPException(status_code=413, detail="文件过大，最大支持 50MB")

        file_path = ASSETS_DIR / unique_name
        with open(file_path, "wb") as f:
            f.write(content)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"文件保存失败: {str(e)}")

    # 构造返回信息
    is_image = ext in IMAGE_EXTENSIONS
    rel_path = f"assets/{unique_name}"
    url = f"/files/{rel_path}"

    return {
        "url": url,
        "filename": original_name,
        "storedName": unique_name,
        "path": rel_path,
        "isImage": is_image,
        "size": len(content),
        "contentType": file.content_type,
    }


@router.post("/upload/multiple")
async def upload_multiple(files: List[UploadFile] = File(...)):
    """批量上传文件"""
    results = []
    for f in files:
        try:
            result = await upload_file(f)
            results.append(result)
        except HTTPException as e:
            results.append({"error": e.detail, "filename": f.filename})
    return {"results": results}


@router.delete("/upload")
async def delete_uploaded_file(path: str):
    """删除已上传的文件"""
    # 防止路径穿越
    clean_path = path.replace("\\", "/").lstrip("/")
    if not clean_path.startswith("assets/"):
        raise HTTPException(status_code=400, detail="只能删除 assets 目录下的文件")

    full_path = KNOWLEDGE_DIR / clean_path
    # 确保在知识库目录内
    if not str(full_path.resolve()).startswith(str(KNOWLEDGE_DIR.resolve())):
        raise HTTPException(status_code=400, detail="非法路径")

    if full_path.exists():
        full_path.unlink()
        return {"message": "删除成功"}
    return {"message": "文件不存在"}
