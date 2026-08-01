"""备份管理路由"""
import mimetypes
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.utils.backup import BACKUP_DIR, create_backup, delete_backup, list_backups

router = APIRouter(prefix="/api/backup", tags=["备份"])


@router.post("")
def make_backup():
    """手动创建备份"""
    try:
        path = create_backup()
        name = Path(path).name
        return {"message": "备份成功", "name": name}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"备份失败: {str(e)}")


@router.get("/list")
def get_backups():
    """获取备份列表"""
    return {"backups": list_backups()}


@router.get("/download/{name}")
def download_backup(name: str):
    """下载备份文件"""
    backup_file = BACKUP_DIR / name
    if not backup_file.exists():
        raise HTTPException(status_code=404, detail="备份文件不存在")
    return FileResponse(
        str(backup_file),
        media_type="application/zip",
        filename=name,
    )


@router.delete("/{name}")
def remove_backup(name: str):
    """删除备份"""
    if delete_backup(name):
        return {"message": "删除成功"}
    raise HTTPException(status_code=404, detail="备份文件不存在")
