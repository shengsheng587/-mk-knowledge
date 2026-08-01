"""文件操作工具"""
import re
import shutil
from pathlib import Path
from typing import Optional, Tuple

import frontmatter
import markdown as md_lib

from app.config import KNOWLEDGE_DIR


def slugify(text: str) -> str:
    """将文本转为 URL 友好的 slug"""
    text = text.strip().lower()
    # 替换空格和特殊字符为连字符
    text = re.sub(r'[^\w一-鿿぀-ゟ゠-ヿ-]', '-', text)
    text = re.sub(r'-+', '-', text)
    text = text.strip('-')
    return text or 'untitled'


def read_note(file_path: str) -> Tuple[str, dict]:
    """读取 Markdown 文件，返回 (内容, 元数据)"""
    full_path = KNOWLEDGE_DIR / file_path
    if not full_path.exists():
        raise FileNotFoundError(f"文件不存在: {file_path}")

    with open(full_path, "r", encoding="utf-8") as f:
        post = frontmatter.load(f)

    content = post.content
    metadata = post.metadata if post.metadata else {}
    return content, metadata


def write_note(file_path: str, content: str, metadata: dict = None) -> str:
    """写入 Markdown 文件，返回相对路径"""
    full_path = KNOWLEDGE_DIR / file_path

    # 确保目录存在
    full_path.parent.mkdir(parents=True, exist_ok=True)

    # 构建带 frontmatter 的内容
    if metadata:
        # 使用 python-frontmatter 写入
        post = frontmatter.Post(content, **metadata)
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(frontmatter.dumps(post))
    else:
        with open(full_path, "w", encoding="utf-8") as f:
            f.write(content)

    # 返回以 knowledge 为基准的相对路径（使用正斜杠）
    return str(full_path.relative_to(KNOWLEDGE_DIR)).replace("\\", "/")


def delete_note(file_path: str) -> bool:
    """删除 Markdown 文件"""
    full_path = KNOWLEDGE_DIR / file_path
    if full_path.exists():
        full_path.unlink()
        return True
    return False


def rename_note(old_path: str, new_path: str) -> bool:
    """重命名 Markdown 文件"""
    old_full = KNOWLEDGE_DIR / old_path
    new_full = KNOWLEDGE_DIR / new_path

    if not old_full.exists():
        return False

    new_full.parent.mkdir(parents=True, exist_ok=True)
    old_full.rename(new_full)
    return True


def get_category_paths() -> list:
    """获取知识库中的目录结构"""
    categories = []
    knowledge_dir = KNOWLEDGE_DIR

    if not knowledge_dir.exists():
        return categories

    def scan_dir(dir_path: Path, parent_slug: str = ""):
        items = sorted(dir_path.iterdir())
        dirs = []
        for item in items:
            if item.is_dir() and not item.name.startswith("."):
                rel_path = str(item.relative_to(knowledge_dir)).replace("\\", "/")
                dirs.append({
                    "name": item.name,
                    "slug": rel_path,
                    "path": rel_path,
                })

        for d in dirs:
            children = scan_dir(knowledge_dir / d["slug"], d["slug"])
            d["children"] = children

        return dirs

    return scan_dir(knowledge_dir)


def render_markdown(text: str) -> str:
    """将 Markdown 渲染为 HTML"""
    extensions = [
        "markdown.extensions.fenced_code",
        "markdown.extensions.codehilite",
        "markdown.extensions.tables",
        "markdown.extensions.toc",
        "markdown.extensions.nl2br",
        "markdown.extensions.sane_lists",
        "markdown.extensions.attr_list",
    ]
    html = md_lib.markdown(text, extensions=extensions)
    return html


def extract_title(content: str) -> str:
    """从 Markdown 内容中提取标题"""
    # 尝试匹配第一个 # 标题
    match = re.search(r'^#\s+(.+)$', content, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return "无标题"


def extract_description(content: str, max_length: int = 200) -> str:
    """从 Markdown 内容中提取描述"""
    # 移除 frontmatter 和标题
    text = re.sub(r'^---.*?---\s*', '', content, flags=re.DOTALL)
    text = re.sub(r'^#\s+.*$', '', text, flags=re.MULTILINE)
    # 移除 Markdown 标记
    text = re.sub(r'[#*`>\[\]()]', '', text)
    text = re.sub(r'\n+', ' ', text).strip()
    if len(text) > max_length:
        text = text[:max_length] + "..."
    return text if text else "暂无内容"


def count_words(content: str) -> int:
    """统计字数（中英文混合）"""
    # 移除 frontmatter
    text = re.sub(r'^---.*?---\s*', '', content, flags=re.DOTALL)
    # 移除 Markdown 标记
    text = re.sub(r'[#*`>\[\]()_\-|]', '', text)
    text = re.sub(r'\s+', '', text)
    return len(text)


def ensure_knowledge_dir():
    """确保知识库目录存在"""
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    # 创建示例目录
    init_dirs = ["技术/Python", "技术/前端", "生活", "阅读笔记"]
    for dir_name in init_dirs:
        (KNOWLEDGE_DIR / dir_name).mkdir(parents=True, exist_ok=True)
