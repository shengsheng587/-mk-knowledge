#!/usr/bin/env python3
"""MK - 我的知识库 · 一键启动脚本"""
import os
import socket
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENCODING = "utf-8"

# Windows 下确保控制台输出不乱码
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding=ENCODING, errors="replace")  # type: ignore
    sys.stderr.reconfigure(encoding=ENCODING, errors="replace")  # type: ignore


def print_banner():
    print("""
    ╔══════════════════════════════════════╗
    ║     MK · 我的知识库                  ║
    ║     个人知识管理系统                 ║
    ╚══════════════════════════════════════╝
    """)


def check_python():
    if sys.version_info < (3, 8):
        print("  !! 需要 Python 3.8+，当前版本:", sys.version)
        sys.exit(1)


def install_deps():
    print("  >> 检查 Python 依赖...")
    try:
        import fastapi  # noqa
        print("     Python 依赖已就绪")
    except ImportError:
        print("    正在安装依赖...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r",
            str(BASE_DIR / "requirements.txt")
        ])
        print("    依赖安装完成")


def sync_notes():
    """同步文件系统中的笔记到数据库索引"""
    print("  >> 同步笔记索引...")
    try:
        result = subprocess.run(
            [sys.executable, str(BASE_DIR / "scripts" / "sync_notes.py")],
            capture_output=True, text=True, cwd=BASE_DIR,
            encoding=ENCODING, errors="replace",
        )
        if result.stdout:
            for line in result.stdout.strip().split("\n"):
                if line.strip():
                    print(f"     {line.strip()}")
        if result.returncode != 0:
            print(f"     同步警告: 返回码 {result.returncode}")
    except Exception as e:
        print(f"     同步提示: {e}")


def port_in_use(port):
    """检查端口是否已被占用"""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(("127.0.0.1", port)) == 0


def free_port(port):
    """尝试释放指定端口（Windows）"""
    try:
        result = subprocess.run(
            f'netstat -ano | findstr :{port}',
            capture_output=True, text=True, shell=True,
            encoding=ENCODING, errors="replace",
        )
        for line in result.stdout.split("\n"):
            parts = line.strip().split()
            if len(parts) >= 5 and "LISTENING" in line.upper():
                pid = parts[-1]
                subprocess.run(
                    ["taskkill", "/F", "/PID", pid],
                    capture_output=True,
                )
                print(f"     已释放端口 {port} (PID: {pid})")
                time.sleep(1)
                return True
    except Exception:
        pass
    return False


def start_backend(port):
    """启动 FastAPI 后端（直接输出到终端，避免编码问题）"""
    print("\n  >> 启动后端服务...")
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = ENCODING
    process = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app",
         "--host", "0.0.0.0", "--port", str(port)],
        cwd=BASE_DIR,
        env=env,
    )
    return process


def check_frontend():
    """检查前端是否可用"""
    frontend_dir = BASE_DIR / "frontend"
    if not frontend_dir.exists():
        return False, None, None

    dist_dir = frontend_dir / "dist"
    has_node = False
    try:
        subprocess.run(["node", "--version"], capture_output=True, check=True)
        subprocess.run(["npm", "--version"], capture_output=True, check=True)
        has_node = True
    except (subprocess.CalledProcessError, FileNotFoundError):
        pass

    return has_node, dist_dir.exists(), frontend_dir


def main():
    print_banner()
    check_python()
    install_deps()

    port = int(os.environ.get("PORT", "8937"))
    url = f"http://localhost:{port}"

    has_node, has_build, frontend_dir = check_frontend()

    # 处理端口占用
    if port_in_use(port):
        print(f"\n  ⚠ 端口 {port} 已被占用")
        free_port(port)
        if port_in_use(port):
            print(f"  !! 无法释放端口 {port}，请手动关闭占用程序后重试")
            sys.exit(1)

    try:
        # 同步笔记
        sync_notes()

        # 启动后端
        backend = start_backend(port)
        time.sleep(2.5)

        # 检查后端是否启动成功
        if backend.poll() is not None:
            print("\n  !! 后端启动失败")
            sys.exit(1)

        # 前端策略
        if has_build:
            print("     前端已构建，由后端统一提供静态文件服务")
            print(f"\n  => 打开: {url}\n")
            webbrowser.open(url)

        elif has_node:
            print("  >> 启动前端开发服务器...")
            frontend = subprocess.Popen(
                ["npx", "vite", "--host"],
                cwd=frontend_dir,
            )
            time.sleep(3)
            dev_url = "http://localhost:5173"
            print(f"  => 打开: {dev_url}")
            print(f"     (API 后端: {url})\n")
            webbrowser.open(dev_url)

        else:
            print(f"\n  => API 文档: {url}/docs")
            print(f"  => 前端: cd frontend && npm install && npm run build\n")
            webbrowser.open(f"{url}/docs")

        print("  按 Ctrl+C 停止服务\n")
        backend.wait()

    except KeyboardInterrupt:
        print("\n  正在停止服务...")
    finally:
        if backend.poll() is None:
            backend.terminate()
            try:
                backend.wait(timeout=5)
            except subprocess.TimeoutExpired:
                backend.kill()
        print("  已停止，再见！\n")


if __name__ == "__main__":
    # 设置多进程启动模式以兼容 Windows
    import multiprocessing
    multiprocessing.freeze_support()
    main()
