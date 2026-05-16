#!/usr/bin/env python3
"""
BQMS helper script.

Usage:
1) python validate.py
2) python validate.py start
3) python validate.py start --install
4) python validate.py validate
"""

from __future__ import annotations

import argparse
import os
import py_compile
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = ROOT_DIR / "backend"
FRONTEND_DIR = ROOT_DIR / "frontend"
HEALTH_URL = "http://127.0.0.1:8000/api/v1/health"
FRONTEND_URL = "http://127.0.0.1:5173"


def _run(cmd: list[str], cwd: Path | None = None) -> subprocess.CompletedProcess:
    # shell=True is required on Windows for .cmd wrappers like npm.bat
    return subprocess.run(cmd, cwd=cwd, check=False, text=True, shell=(sys.platform == "win32"))


def _require_cmd(cmd: str, hint: str) -> None:
    result = _run([cmd, "--version"])
    if result.returncode != 0:
        raise RuntimeError(hint)


def _wait_for_http(url: str, timeout_seconds: int) -> bool:
    deadline = time.time() + timeout_seconds
    request = Request(url, method="GET")
    while time.time() < deadline:
        try:
            with urlopen(request, timeout=3) as response:
                return 200 <= response.status < 500
        except URLError:
            time.sleep(1)
    return False


def _terminate_process(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        process.kill()


def validate() -> int:
    print("=" * 70)
    print("BQMS VALIDATION")
    print("=" * 70)

    py_files = sorted((BACKEND_DIR / "app").rglob("*.py"))
    python_errors: list[str] = []
    for file_path in py_files:
        try:
            py_compile.compile(str(file_path), doraise=True)
            print(f"PASS  {file_path.relative_to(ROOT_DIR)}")
        except py_compile.PyCompileError as exc:
            python_errors.append(f"{file_path.relative_to(ROOT_DIR)}: {exc}")
            print(f"FAIL  {file_path.relative_to(ROOT_DIR)}")

    npm_ok = _run(["npm", "--version"]).returncode == 0
    frontend_ok = True

    if npm_ok:
        print("\nRunning frontend install/build...")
        if _run(["npm", "install"], cwd=FRONTEND_DIR).returncode != 0:
            frontend_ok = False
        elif _run(["npm", "run", "build"], cwd=FRONTEND_DIR).returncode != 0:
            frontend_ok = False
    else:
        frontend_ok = False
        print("\nSKIP  npm not found; frontend build not validated.")

    print("\n" + "=" * 70)
    print("SUMMARY")
    print("=" * 70)
    print(f"Python syntax: {'PASS' if not python_errors else 'FAIL'}")
    print(f"Frontend build: {'PASS' if frontend_ok else 'FAIL'}")

    if python_errors:
        print("\nPython errors:")
        for item in python_errors:
            print(f"- {item}")
        return 1

    return 0 if frontend_ok else 1


def start(install: bool) -> int:
    if install:
        print("Installing backend dependencies...")
        if _run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], cwd=BACKEND_DIR).returncode != 0:
            return 1

        print("Installing frontend dependencies...")
        if _run(["npm", "install"], cwd=FRONTEND_DIR).returncode != 0:
            return 1

    _require_cmd("npm", "npm 未安装或不可用，请先安装 Node.js")

    env = os.environ.copy()
    env.setdefault("DATABASE_URL", "sqlite:///./bqms.db")

    backend_cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
        "--reload",
    ]
    frontend_cmd = ["npm", "run", "dev", "--", "--host", "127.0.0.1", "--port", "5173"]

    print("Starting backend...")
    backend_proc = subprocess.Popen(backend_cmd, cwd=BACKEND_DIR, env=env, shell=False)

    if not _wait_for_http(HEALTH_URL, timeout_seconds=60):
        _terminate_process(backend_proc)
        print("后端启动失败：未在 60 秒内通过健康检查")
        return 1

    print("Starting frontend...")
    frontend_proc = subprocess.Popen(frontend_cmd, cwd=FRONTEND_DIR, env=env, shell=(sys.platform == "win32"))

    print("\n启动成功：")
    print(f"- 前端: {FRONTEND_URL}")
    print("- 后端: http://127.0.0.1:8000/docs")
    print("按 Ctrl+C 可同时停止前后端")

    try:
        while True:
            time.sleep(1)
            if backend_proc.poll() is not None:
                print("后端进程已退出")
                return backend_proc.returncode or 1
            if frontend_proc.poll() is not None:
                print("前端进程已退出")
                return frontend_proc.returncode or 1
    except KeyboardInterrupt:
        print("\n正在停止服务...")
        return 0
    finally:
        _terminate_process(frontend_proc)
        _terminate_process(backend_proc)


def main() -> int:
    parser = argparse.ArgumentParser(description="BQMS 一键启动与校验脚本")
    subparsers = parser.add_subparsers(dest="command")

    start_parser = subparsers.add_parser("start", help="一键启动后端和前端")
    start_parser.add_argument("--install", action="store_true", help="启动前安装依赖")

    subparsers.add_parser("validate", help="执行 Python 语法检查 + 前端构建检查")

    args = parser.parse_args()
    if args.command in (None, "start"):
        return start(install=getattr(args, "install", False))
    if args.command == "validate":
        return validate()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
