"""网页剪藏路由：抓取网页正文保存为笔记"""
import re

import requests
import trafilatura
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter(prefix="/api/clipper", tags=["网页剪藏"])

_HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
}


class ClipRequest(BaseModel):
    url: str


@router.post("")
def clip_webpage(data: ClipRequest):
    """抓取网页并提取正文"""
    url = data.url.strip()
    if not url.startswith(("http://", "https://")):
        raise HTTPException(status_code=400, detail="请输入有效的网址（以 http:// 或 https:// 开头）")

    try:
        # 下载页面（自定义 headers 提高成功率）
        resp = requests.get(url, headers=_HEADERS, timeout=15, allow_redirects=True)
        resp.raise_for_status()
        # 尝试用响应编码，否则用 utf-8
        if resp.encoding and resp.encoding.lower() not in ("utf-8", "utf8"):
            resp.encoding = resp.apparent_encoding or "utf-8"
        downloaded = resp.text
        if not downloaded:
            raise HTTPException(status_code=502, detail="无法访问该网页，请检查网址或网络")

        # 提取正文
        # 尝试多种提取参数组合，取内容最完整的（提高召回率，避免遗漏区块）
        candidates = [
            # 默认参数
            dict(include_formatting=True, include_tables=True, output_format="markdown"),
            # 高召回率
            dict(favor_recall=True, include_formatting=True, include_tables=True, output_format="markdown"),
            # 高召回率 + 保留链接
            dict(favor_recall=True, include_formatting=True, include_tables=True,
                 output_format="markdown", include_links=True),
            # 宽松模式（不裁剪区块）
            dict(favor_recall=True, include_formatting=True, include_tables=True,
                 include_comments=True, include_links=True,
                 output_format="markdown", deduplicate=False),
        ]

        content = ""
        for kwargs in candidates:
            try:
                text = trafilatura.extract(downloaded, **kwargs)
                if text and len(text) > len(content):
                    content = text
            except Exception:
                continue

        if not content:
            raise HTTPException(status_code=422, detail="未能从该网页提取到正文内容")

        # 提取标题：优先取 <title>
        title = ""
        title_match = re.search(r'<title[^>]*>([^<]+)</title>', downloaded, re.IGNORECASE)
        if title_match:
            title = title_match.group(1).strip().split(" - ")[0][:80]
        if not title:
            title = url

    except HTTPException:
        raise
    except requests.Timeout:
        raise HTTPException(status_code=504, detail="网页访问超时，请稍后重试")
    except requests.RequestException as e:
        raise HTTPException(status_code=502, detail=f"无法访问该网页: {str(e)[:100]}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"抓取失败: {str(e)[:100]}")

    return {
        "url": url,
        "title": title,
        "content": content,
        "suggestedTitle": f"剪藏: {title}",
    }
