"""调用 pytest 执行套件。"""

from __future__ import annotations



import subprocess

import sys

from dataclasses import dataclass

from datetime import datetime

from pathlib import Path



from core.allure_report import generate_allure_html



ROOT = Path(__file__).resolve().parents[1]



SUITE_MARKERS = {

    "smoke": ["-m", "smoke"],

    "login": ["-m", "login"],

    "health": ["-m", "health"],

    "community": ["-m", "community"],

    "order": ["-m", "order"],

    "scenario": ["-m", "scenario"],
    # 全量但不含需本地 MySQL 的用例（适合公网 env_prod）
    "full_online": ["cases/ruoyi", "-m", "not needs_mysql"],
    "full": ["cases/ruoyi"],
}





@dataclass

class RunResult:

    returncode: int

    report_path: Path

    allure_report_path: Path | None

    log_path: Path

    stdout: str

    stderr: str

    started_at: datetime

    finished_at: datetime





def run_suite(suite: str = "smoke", task_id: int | None = None) -> RunResult:

    started = datetime.now()

    reports_root = ROOT / "reports"

    if task_id is not None:

        out_dir = reports_root / f"task_{task_id}"

    else:

        out_dir = reports_root / "last"

    out_dir.mkdir(parents=True, exist_ok=True)



    report_path = out_dir / "report.html"

    log_path = out_dir / "pytest.log"

    allure_results = out_dir / "allure-results"

    allure_report_dir = out_dir / "allure-report"



    args = [

        sys.executable,

        "-m",

        "pytest",

        "-v",

        "--tb=short",

        f"--html={report_path}",

        "--self-contained-html",

        f"--alluredir={allure_results}",

    ]

    extra = SUITE_MARKERS.get(suite, SUITE_MARKERS["smoke"])

    if suite == "full":

        args.extend(extra)

    else:

        args.extend(extra)



    proc = subprocess.run(

        args,

        cwd=str(ROOT),

        capture_output=True,

        text=True,

        encoding="utf-8",

        errors="replace",

    )

    log_path.write_text(proc.stdout + "\n" + proc.stderr, encoding="utf-8")

    finished = datetime.now()



    allure_index = generate_allure_html(allure_results, allure_report_dir)



    return RunResult(

        returncode=proc.returncode,

        report_path=report_path,

        allure_report_path=allure_index,

        log_path=log_path,

        stdout=proc.stdout,

        stderr=proc.stderr,

        started_at=started,

        finished_at=finished,

    )


