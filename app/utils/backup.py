"""自动备份模块：打包知识库 + 数据库，定时执行"""
import threading
import time
import zipfile
from datetime import datetime
from pathlib import Path

from app.config import BASE_DIR, KNOWLEDGE_DIR

BACKUP_DIR = BASE_DIR / "backups"
# 保留最近 N 份备份
KEEP_COUNT = 20
# 备份间隔（秒）：默认 6 小时
DEFAULT_INTERVAL = 6 * 3600


def create_backup() -> str:
    """创建一次完整备份，返回备份文件路径"""
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_file = BACKUP_DIR / f"backup_{timestamp}.zip"

    with zipfile.ZipFile(backup_file, "w", zipfile.ZIP_DEFLATED) as zf:
        # 打包 knowledge 目录下所有文件
        if KNOWLEDGE_DIR.exists():
            for f in KNOWLEDGE_DIR.rglob("*"):
                if f.is_file():
                    try:
                        zf.write(f, f.relative_to(BASE_DIR))
                    except Exception:
                        continue

        # 打包数据库
        db_file = BASE_DIR / "knowledge.db"
        if db_file.exists():
            try:
                zf.write(db_file, "knowledge.db")
            except Exception:
                pass

    _cleanup_old_backups()
    return str(backup_file)


def _cleanup_old_backups():
    """删除超出保留数量的旧备份"""
    try:
        backups = sorted(BACKUP_DIR.glob("backup_*.zip"))
        for old in backups[:-KEEP_COUNT]:
            old.unlink()
    except Exception:
        pass


def list_backups() -> list:
    """列出所有备份"""
    if not BACKUP_DIR.exists():
        return []
    result = []
    for f in sorted(BACKUP_DIR.glob("backup_*.zip"), reverse=True):
        stat = f.stat()
        result.append({
            "name": f.name,
            "size": stat.st_size,
            "createdAt": datetime.fromtimestamp(stat.st_mtime).isoformat(),
        })
    return result


def delete_backup(name: str) -> bool:
    """删除指定备份"""
    backup_file = BACKUP_DIR / name
    if backup_file.exists() and backup_file.is_file():
        backup_file.unlink()
        return True
    return False


def start_backup_scheduler(interval: int = DEFAULT_INTERVAL):
    """启动后台定时备份线程"""
    started = threading.Event()
    thread = threading.Thread(
        target=_scheduler_loop,
        args=(interval, started),
        daemon=True,
        name="backup-scheduler",
    )
    thread.start()
    return started


def _scheduler_loop(interval: int, started: threading.Event):
    started.set()
    while True:
        time.sleep(interval)
        try:
            path = create_backup()
            print(f"  ✓ 自动备份完成: {Path(path).name}")
        except Exception as e:
            print(f"  ⚠ 自动备份失败: {e}")
