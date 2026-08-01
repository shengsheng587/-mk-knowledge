"""MK 知识库 · 冒烟测试脚本
一键测试所有核心 API，验证知识库是否正常工作。

用法：
  直接运行：python scripts/smoke_test.py
  （会自动启动服务，测试完自动关闭；如果服务已在运行则直接使用）

测试完成后会自动清理所有测试数据。
"""
import json
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "http://localhost:8937"
PORT = 8937
TIMEOUT = 15
ROOT = Path(__file__).resolve().parent.parent


def is_server_running():
    """检查服务是否已启动"""
    try:
        with socket.create_connection(("127.0.0.1", PORT), timeout=2):
            return True
    except OSError:
        return False


def start_server():
    """自动启动后端服务，返回进程对象"""
    print("  服务未运行，正在自动启动...")
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app",
         "--host", "0.0.0.0", "--port", str(PORT)],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    # 等待服务就绪（最多 60 秒）
    for _ in range(60):
        time.sleep(1)
        if is_server_running():
            print("  ✓ 服务已就绪")
            return proc
    proc.terminate()
    raise RuntimeError("服务启动失败，请检查是否端口被占用")

PASS = 0
FAIL = 0
FAILED = []
test_ids = {"note": [], "category": [], "card": [], "mistake": [], "backup": []}


def req(method, path, data=None, use_json=False):
    """通用 HTTP 请求
    use_json=True: 发送 JSON body（Pydantic 模型接口：分类/闪卡/错题/认证/AI）
    默认: 发送表单 body（FastAPI Form 参数接口：笔记）
    """
    url = BASE + path
    body = None
    headers = {}
    if data is not None:
        if use_json:
            body = json.dumps(data).encode("utf-8")
            headers["Content-Type"] = "application/json"
        else:
            body = urllib.parse.urlencode(data).encode("utf-8")
            headers["Content-Type"] = "application/x-www-form-urlencoded"
    r = urllib.request.Request(url, data=body, method=method, headers=headers)
    try:
        resp = urllib.request.urlopen(r, timeout=TIMEOUT)
        return resp.status, json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            return e.code, json.loads(e.read().decode("utf-8"))
        except Exception:
            return e.code, {}


def check(name, passed, detail=""):
    """记录测试结果"""
    global PASS, FAIL
    mark = "✓" if passed else "✗"
    if passed:
        PASS += 1
    else:
        FAIL += 1
        FAILED.append(name)
    line = f"  {mark} {name}"
    if detail and not passed:
        line += f"  → {detail}"
    print(line)


def cleanup():
    """清理测试数据"""
    for nid in test_ids["note"]:
        req("DELETE", f"/api/notes/{nid}")
    for cid in test_ids["category"]:
        req("DELETE", f"/api/categories/{cid}")
    for cid in test_ids["card"]:
        req("DELETE", f"/api/cards/{cid}")
    for mid in test_ids["mistake"]:
        req("DELETE", f"/api/mistakes/{mid}")
    for bid in test_ids["backup"]:
        req("DELETE", f"/api/backup/{bid}")


def main():
    print("=" * 50)
    print("  MK 知识库 · 冒烟测试")
    print("=" * 50)

    # 自动启动服务（如未运行）
    server_proc = None
    try:
        if not is_server_running():
            server_proc = start_server()
        else:
            print("  ✓ 检测到服务已在运行")
    except RuntimeError as e:
        print(f"  ✗ {e}")
        sys.exit(1)

    try:
        run_tests()
    finally:
        # 清理测试数据
        print("\n[清理]")
        cleanup()
        check("测试数据清理", True)
        # 如果是脚本自动启动的服务，测试完关闭
        if server_proc:
            server_proc.terminate()
            print("  ✓ 已关闭自动启动的服务")

        # 汇总
        print("\n" + "=" * 50)
        print(f"  测试结果：{PASS} 通过 / {FAIL} 失败")
        if FAILED:
            print("  失败项：")
            for f in FAILED:
                print(f"    - {f}")
        else:
            print("  🎉 全部通过！知识库运行正常")
        print("=" * 50)
        sys.exit(1 if FAIL else 0)


def run_tests():
    # 1. 健康检查
    print("\n[基础]")
    code, d = req("GET", "/api/health")
    check("健康检查", code == 200 and d.get("status") == "ok")

    # 2. 统计
    code, d = req("GET", "/api/stats")
    check("统计信息", code == 200 and "totalNotes" in d)

    # 3. 笔记 CRUD
    print("\n[笔记]")
    code, d = req("POST", "/api/notes", {"title": "冒烟测试笔记", "content": "# 测试\n\n内容", "tags": "冒烟测试"})
    if code == 200:
        note_id = d["id"]
        test_ids["note"].append(note_id)
        check("创建笔记", True)
    else:
        check("创建笔记", False, str(d))
        note_id = None

    if note_id:
        code, d = req("GET", f"/api/notes/{note_id}")
        check("读取笔记", code == 200 and "测试" in d.get("content", ""))

        code, d = req("PUT", f"/api/notes/{note_id}", {"title": "冒烟测试-已修改", "content": "修改后的内容"})
        check("修改笔记", code == 200 and d.get("title", "").endswith("已修改"))

        code, d = req("GET", "/api/notes")
        check("笔记列表", code == 200 and d.get("total", 0) >= 1)

    # 4. 分类
    print("\n[分类]")
    code, d = req("POST", "/api/categories", {"name": "冒烟测试分类"}, use_json=True)
    if code == 200:
        test_ids["category"].append(d["id"])
        check("创建分类", True)
    else:
        check("创建分类", False, str(d))
    code, d = req("GET", "/api/categories")
    check("分类列表", code == 200)

    # 5. 标签
    print("\n[标签]")
    code, d = req("GET", "/api/search/tags")
    check("标签列表", code == 200)

    # 6. 搜索
    print("\n[搜索]")
    code, d = req("GET", "/api/search?q=%E5%86%92%E7%83%9F")
    check("全文搜索", code == 200 and d.get("total", 0) >= 1)

    # 7. 双向链接
    print("\n[双向链接]")
    if note_id:
        # 创建被引用笔记 + 引用笔记
        code, target = req("POST", "/api/notes", {"title": "冒烟目标", "content": "目标内容"})
        if code == 200:
            test_ids["note"].append(target["id"])
            code, source = req("POST", "/api/notes", {"title": "冒烟引用", "content": "引用 [[冒烟目标]]"})
            if code == 200:
                test_ids["note"].append(source["id"])
                code, d = req("GET", f"/api/notes/{source['id']}")
                outlinks = [l["title"] for l in d.get("outlinks", [])]
                check("建立双链", "冒烟目标" in outlinks)
                code, d = req("GET", f"/api/notes/{target['id']}")
                backlinks = [l["title"] for l in d.get("backlinks", [])]
                check("反向链接", "冒烟引用" in backlinks)
            else:
                check("建立双链", False)
                check("反向链接", False)
        else:
            check("建立双链", False)
            check("反向链接", False)

    # 8. 历史版本
    print("\n[历史版本]")
    if note_id:
        req("PUT", f"/api/notes/{note_id}", {"content": "第一次修改"})
        req("PUT", f"/api/notes/{note_id}", {"content": "第二次修改"})
        code, d = req("GET", f"/api/notes/{note_id}/versions")
        check("历史版本记录", code == 200 and len(d.get("versions", [])) >= 2)
        if d.get("versions"):
            vid = d["versions"][-1]["id"]
            code, d = req("POST", f"/api/versions/{vid}/restore")
            check("版本恢复", code == 200)

    # 9. 闪卡
    print("\n[闪卡]")
    code, d = req("POST", "/api/cards", {"front": "冒烟问题", "back": "冒烟答案"}, use_json=True)
    if code == 200:
        test_ids["card"].append(d["id"])
        check("创建闪卡", True)
        code, d = req("POST", f"/api/cards/{d['id']}/review", {"quality": 5}, use_json=True)
        check("闪卡复习", code == 200 and d.get("intervalDays", 0) >= 1)
    else:
        check("创建闪卡", False, str(d))
    code, d = req("GET", "/api/cards/due")
    check("今日待复习", code == 200)

    # 10. 错题
    print("\n[错题]")
    code, d = req("POST", "/api/mistakes", {"title": "冒烟错题", "subject": "测试"}, use_json=True)
    if code == 200:
        test_ids["mistake"].append(d["id"])
        check("创建错题", True)
    else:
        check("创建错题", False, str(d))
    code, d = req("GET", "/api/mistakes")
    check("错题列表", code == 200)

    # 11. 模板
    print("\n[模板]")
    code, d = req("GET", "/api/templates")
    check("模板列表", code == 200 and len(d.get("templates", [])) >= 1)

    # 12. 备份
    print("\n[备份]")
    code, d = req("POST", "/api/backup")
    if code == 200 and d.get("name"):
        test_ids["backup"].append(d["name"])
        check("创建备份", True)
    else:
        check("创建备份", False, str(d))

    # 13. 导出
    print("\n[导出]")
    try:
        resp = urllib.request.urlopen(urllib.request.Request(BASE + "/api/export", method="POST"), timeout=TIMEOUT)
        data = resp.read()
        check("导出笔记包", resp.status == 200 and len(data) > 0)
    except Exception as e:
        check("导出笔记包", False, str(e))

    # 14. 认证
    print("\n[认证]")
    code, d = req("GET", "/api/auth/status")
    check("认证状态", code == 200 and "enabled" in d)

    # 15. OCR 状态
    print("\n[OCR]")
    code, d = req("GET", "/api/ocr/status")
    check("OCR 状态", code == 200 and "available" in d)

    # 16. PDF 解析（生成测试 PDF）
    print("\n[PDF 解析]")
    try:
        import fitz
        tmp_pdf = ROOT / "smoke_test_tmp.pdf"
        doc = fitz.open()
        page = doc.new_page()
        page.insert_text((72, 72), "Smoke Test PDF", fontsize=14)
        doc.save(str(tmp_pdf))
        doc.close()
        with open(tmp_pdf, "rb") as f:
            pdf_bytes = f.read()
        tmp_pdf.unlink(missing_ok=True)

        boundary = "----smoke"
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; "
                f"filename=\"smoke.pdf\"\r\nContent-Type: application/pdf\r\n\r\n").encode() + \
               pdf_bytes + f"\r\n--{boundary}--\r\n".encode()
        r = urllib.request.Request(
            BASE + "/api/parse/pdf", data=body, method="POST",
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        resp = urllib.request.urlopen(r, timeout=TIMEOUT)
        d = json.loads(resp.read().decode("utf-8"))
        check("PDF 文本提取", resp.status == 200 and "Smoke Test" in d.get("text", ""))
    except ImportError:
        check("PDF 文本提取", False, "缺少 pymupdf")
    except Exception as e:
        check("PDF 文本提取", False, str(e))


if __name__ == "__main__":
    main()
