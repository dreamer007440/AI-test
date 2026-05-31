"""FastAPI 平台雏形：触发执行 + 查看任务。"""
from __future__ import annotations

import re
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session

from atp_web.database import TestTask, get_db, init_db
from core.config_loader import load_env_config
from engine.runner import run_suite

app = FastAPI(title="银龄智伴接口自动化测试平台", version="0.1.0")
templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))


@app.on_event("startup")
def on_startup():
    init_db()


def _parse_counts(stdout: str) -> tuple[int, int, int]:
    passed = failed = 0
    m = re.search(r"(\d+) passed", stdout)
    if m:
        passed = int(m.group(1))
    m = re.search(r"(\d+) failed", stdout)
    if m:
        failed = int(m.group(1))
    m = re.search(r"(\d+) error", stdout)
    if m:
        failed += int(m.group(1))
    return passed + failed, passed, failed


def _allure_report_dir(task: TestTask) -> Path | None:
    if not task.allure_report_path:
        return None
    index = Path(task.allure_report_path)
    if not index.exists():
        return None
    return index.parent if index.is_file() else index


def _safe_file_in_dir(base_dir: Path, relative: str) -> Path | None:
    base_dir = base_dir.resolve()
    rel = relative.replace("\\", "/").lstrip("/")
    if not rel:
        rel = "index.html"
    target = (base_dir / rel).resolve()
    try:
        target.relative_to(base_dir)
    except ValueError:
        return None
    return target if target.is_file() else None


@app.get("/", response_class=HTMLResponse)
def index(request: Request, db: Session = Depends(get_db)):
    cfg = load_env_config()
    tasks = db.query(TestTask).order_by(TestTask.id.desc()).limit(20).all()
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "base_url": cfg.get("base_url"),
            "tasks": tasks,
        },
    )


@app.post("/tasks/run")
def run_task(suite: str = Form("smoke"), db: Session = Depends(get_db)):
    task = TestTask(suite=suite, status="running")
    db.add(task)
    db.commit()
    db.refresh(task)

    result = run_suite(suite, task_id=task.id)
    total, passed, failed = _parse_counts(result.stdout)

    task.status = "success" if result.returncode == 0 else "failed"
    task.total = total
    task.passed = passed
    task.failed = failed
    task.report_path = str(result.report_path)
    task.allure_report_path = (
        str(result.allure_report_path) if result.allure_report_path else None
    )
    task.log_path = str(result.log_path)
    task.message = (result.stderr or "")[:2000] or None
    task.started_at = result.started_at
    task.finished_at = result.finished_at
    db.commit()

    return RedirectResponse(url="/", status_code=303)


@app.get("/reports/{task_id}", response_class=HTMLResponse)
def view_html_report(task_id: int, type: str = "html", db: Session = Depends(get_db)):
    if type == "allure":
        return RedirectResponse(url=f"/allure/{task_id}/", status_code=302)

    task = db.get(TestTask, task_id)
    if not task or not task.report_path:
        return HTMLResponse("报告不存在", status_code=404)
    path = Path(task.report_path)
    if not path.exists():
        return HTMLResponse("报告文件未找到", status_code=404)
    return HTMLResponse(path.read_text(encoding="utf-8"))


@app.get("/allure/{task_id}")
@app.get("/allure/{task_id}/")
def allure_index(task_id: int, db: Session = Depends(get_db)):
    return RedirectResponse(url=f"/allure/{task_id}/index.html", status_code=302)


@app.get("/allure/{task_id}/{file_path:path}")
def serve_allure_static(task_id: int, file_path: str, db: Session = Depends(get_db)):
    """托管完整 Allure 目录（index.html、assets/、data/ 等）。"""
    task = db.get(TestTask, task_id)
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在")

    report_dir = _allure_report_dir(task)
    if not report_dir:
        raise HTTPException(
            status_code=404,
            detail="Allure 报告未生成，请重新执行任务",
        )

    target = _safe_file_in_dir(report_dir, file_path)
    if not target:
        raise HTTPException(status_code=404, detail=f"文件不存在: {file_path}")

    return FileResponse(target)
