"""命令行执行入口（不启动 Web 也能跑）。"""
import argparse
import sys

from engine.runner import run_suite


def _safe_print(text: str) -> None:
    try:
        print(text)
    except UnicodeEncodeError:
        print(text.encode(sys.stdout.encoding or "utf-8", errors="replace").decode(
            sys.stdout.encoding or "utf-8", errors="replace"
        ))


def main():
    parser = argparse.ArgumentParser(description="银龄智伴接口自动化 CLI")
    parser.add_argument(
        "--suite",
        default="smoke",
        choices=[
            "smoke", "login", "health", "community", "order", "scenario",
            "full", "full_online",
        ],
        help="测试套件",
    )
    args = parser.parse_args()
    print(f"执行套件: {args.suite} ...")
    result = run_suite(args.suite)
    if result.stdout:
        _safe_print(result.stdout)
    if result.stderr:
        _safe_print(result.stderr)
    print(f"HTML 报告: {result.report_path}")
    if result.allure_report_path:
        print(f"Allure 报告: {result.allure_report_path}")
        print("  打开方式: scripts\\open_allure.bat  或  allure open reports\\last\\allure-report")
        print("  勿用 file:// 双击 index.html（会显示 500 Failed to fetch）")
    else:
        print("Allure 报告: 未生成（需安装 Allure CLI，见 README）")
    print(f"日志: {result.log_path}")
    sys.exit(result.returncode)


if __name__ == "__main__":
    main()
