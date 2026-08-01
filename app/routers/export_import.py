"""批量导出/导入路由"""
import io
import zipfile
from datetime import datetime
from urllib.parse import quote

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from app.config import KNOWLEDGE_DIR

router = APIRouter(prefix="/api", tags=["导入导出"])

MAX_IMPORT_SIZE = 200 * 1024 * 1024  # 200MB


@router.post("/export")
def export_all():
    """导出全部笔记为 Markdown zip 包"""
    if not KNOWLEDGE_DIR.exists():
        raise HTTPException(status_code=404, detail="知识库为空")

    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in KNOWLEDGE_DIR.rglob("*"):
            if f.is_file():
                rel = f.relative_to(KNOWLEDGE_DIR)
                zf.write(f, f"knowledge/{rel}")

    buffer.seek(0)
    filename = f"知识库导出_{datetime.now().strftime('%Y%m%d_%H%M')}.zip"

    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"},
    )


@router.post("/import")
async def import_zip(file: UploadFile = File(...)):
    """导入知识库 zip 包（解压并合并到 knowledge/）"""
    if not (file.filename or "").lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="只支持 zip 文件")

    try:
        content = await file.read()
        if len(content) > MAX_IMPORT_SIZE:
            raise HTTPException(status_code=413, detail="文件过大，最大支持 200MB")

        if not KNOWLEDGE_DIR.exists():
            KNOWLEDGE_DIR.mkdir(parents=True)

        imported = 0
        with zipfile.ZipFile(io.BytesIO(content)) as zf:
            for member in zf.infolist():
                # 安全：防止路径穿越
                name = member.filename.replace("\\", "/")
                # 只导入 markdown 和 assets
                if member.is_dir():
                    continue
                if name.startswith("knowledge/"):
                    name = name[len("knowledge/"):]
                if not name or name.startswith("__MACOSX") or name.startswith("."):
                    continue
                if not (name.endswith(".md") or name.startswith("assets/")):
                    continue

                target = (KNOWLEDGE_DIR / name).resolve()
                if not str(target).startswith(str(KNOWLEDGE_DIR.resolve())):
                    continue

                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(zf.read(member))
                imported += 1

        if imported == 0:
            raise HTTPException(status_code=422, detail="压缩包中没有找到 Markdown 笔记")

        # 重新同步索引
        from scripts.sync_notes import sync_all
        sync_all()

        return {"message": f"导入成功，共 {imported} 个文件", "imported": imported}
    except HTTPException:
        raise
    except zipfile.BadZipFile:
        raise HTTPException(status_code=400, detail="无效的 zip 文件")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")
