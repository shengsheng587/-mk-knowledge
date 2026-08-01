"""FastAPI 应用入口"""
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import APP_DESCRIPTION, APP_TITLE, APP_VERSION, BASE_DIR, KNOWLEDGE_DIR
from app.database import init_db
from app.routers import (
    ai, auth, backup, categories, clipper, export_import, flashcards, graph, mistakes,
    notes, ocr, pdf, search, stats, templates, upload, versions,
)


def sync_notes_to_db():
    """启动时自动同步知识库文件到数据库索引"""
    try:
        from app.utils.file_utils import KNOWLEDGE_DIR as KD
        from app.models import Note
        from app.database import SessionLocal

        db = SessionLocal()
        existing = {n.file_path: n for n in db.query(Note).all()}
        count = 0

        for md_file in KD.rglob("*.md"):
            rel_path = str(md_file.relative_to(KD)).replace("\\", "/")
            if rel_path not in existing:
                from app.utils.file_utils import extract_title, extract_description, count_words
                with open(md_file, "r", encoding="utf-8") as f:
                    content = f.read()
                note = Note(
                    title=extract_title(content),
                    file_path=rel_path,
                    description=extract_description(content),
                    word_count=count_words(content),
                )
                db.add(note)
                count += 1

        if count:
            db.commit()
            print(f"  ✓ 自动同步了 {count} 篇新笔记")

        db.close()
    except Exception as e:
        print(f"  ⚠ 笔记同步跳过: {e}")

app = FastAPI(title=APP_TITLE, version=APP_VERSION, description=APP_DESCRIPTION)

# CORS 配置（允许前端开发服务器访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# 禁用 HTML 页面缓存，避免前端更新后浏览器加载旧版本
@app.middleware("http")
async def no_cache_html(request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path in ("", "/") or path.endswith((".html", ".js", ".css")):
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


# 访问认证中间件（可选启用）
from app.services.auth import is_login_enabled, validate_token


@app.middleware("http")
async def auth_middleware(request, call_next):
    from fastapi.responses import JSONResponse
    path = request.url.path
    # 登录保护开启时，校验所有 API 请求（认证接口本身除外）
    if path.startswith("/api/") and not path.startswith("/api/auth/") and path != "/api/health":
        if is_login_enabled():
            token = request.headers.get("Authorization", "")
            if token.startswith("Bearer "):
                token = token[7:]
            if not validate_token(token):
                return JSONResponse({"detail": "未登录或登录已过期"}, status_code=401)
    return await call_next(request)


@app.on_event("startup")
def on_startup():
    """应用启动时初始化"""
    init_db()
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    sync_notes_to_db()
    # 启动自动备份调度（默认每 6 小时）
    from app.utils.backup import start_backup_scheduler
    start_backup_scheduler()
    # 后台预加载 OCR 引擎（避免首次识别等待）
    import threading
    def _preload_ocr():
        try:
            from app.routers.ocr import _get_engine
            _get_engine()
            print("  ✓ OCR 引擎已就绪")
        except Exception as e:
            print(f"  ⚠ OCR 引擎预加载跳过: {e}")
    threading.Thread(target=_preload_ocr, daemon=True).start()


@app.get("/api/health")
def health_check():
    """健康检查"""
    return {"status": "ok", "version": APP_VERSION}


# 注册 API 路由（必须优先于静态文件）
app.include_router(notes.router)
app.include_router(categories.router)
app.include_router(search.router)
app.include_router(stats.router)
app.include_router(upload.router)
app.include_router(backup.router)
app.include_router(graph.router)
app.include_router(ai.router)
app.include_router(templates.router)
app.include_router(clipper.router)
app.include_router(pdf.router)
app.include_router(flashcards.router)
app.include_router(mistakes.router)
app.include_router(versions.router)
app.include_router(export_import.router)
app.include_router(auth.router)
app.include_router(ocr.router)


# 挂载知识库文件（支持直接访问）
if KNOWLEDGE_DIR.exists():
    app.mount("/files", StaticFiles(directory=str(KNOWLEDGE_DIR)), name="knowledge")

# 前端静态资源（构建产物）
frontend_dist = BASE_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=str(frontend_dist / "assets")), name="static-assets")

    # SPA fallback：非 API/文件的 GET 请求返回 index.html（支持 /ai /graph 等前端路由）
    @app.get("/{full_path:path}")
    async def spa_fallback(full_path: str):
        from fastapi import HTTPException
        from fastapi.responses import FileResponse
        if full_path.startswith(("api/", "files/", "assets/")):
            raise HTTPException(status_code=404)
        file = frontend_dist / full_path
        if file.is_file():
            return FileResponse(file)
        index_file = frontend_dist / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
        raise HTTPException(status_code=404)
