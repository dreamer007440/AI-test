"""生成 Allure HTML 报告（需本机安装 Allure 命令行）。"""
from __future__ import annotations

import logging
import os
import shutil
import subprocess
from pathlib import Path

from core.config_loader import load_env_config

logger = logging.getLogger(__name__)


def resolve_allure_bin() -> str | None:
    """查找 allure 可执行文件（兼容 Scoop / 未刷新 PATH 的 CMD）。"""
    cfg = load_env_config()
    custom = (cfg.get("allure") or {}).get("bin")
    if custom:
        p = Path(custom).expanduser()
        if p.exists():
            return str(p)

    found = shutil.which("allure")
    if found:
        return found

    home = Path.home()
    candidates = [
        home / "scoop" / "shims" / "allure.cmd",
        home / "scoop" / "shims" / "allure.exe",
        home / "scoop" / "shims" / "allure",
        home / "scoop" / "apps" / "allure" / "current" / "bin" / "allure.bat",
    ]
    for path in candidates:
        if path.exists():
            return str(path)

    shim_dir = home / "scoop" / "shims"
    if shim_dir.is_dir():
        path_env = os.environ.get("PATH", "")
        if str(shim_dir) not in path_env:
            os.environ["PATH"] = f"{shim_dir};{path_env}"
        found = shutil.which("allure")
        if found:
            return found

    return None


def generate_allure_html(allure_results: Path, output_dir: Path) -> Path | None:
    """将 pytest --alluredir 产物转为可浏览的 HTML。"""
    if not allure_results.is_dir() or not any(allure_results.iterdir()):
        return None

    allure_bin = resolve_allure_bin()
    if not allure_bin:
        logger.warning(
            "未找到 allure 命令，跳过 Allure HTML 生成。"
            "请确认已 scoop install allure，并在新终端重启 uvicorn；"
            "或在 config/env_dev.yaml 设置 allure.bin。"
        )
        return None

    output_dir.mkdir(parents=True, exist_ok=True)
    proc = subprocess.run(
        [allure_bin, "generate", str(allure_results), "-o", str(output_dir), "--clean"],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    if proc.returncode != 0:
        logger.warning("allure generate 失败: %s", proc.stderr or proc.stdout)
        return None

    index = output_dir / "index.html"
    return index if index.exists() else None
