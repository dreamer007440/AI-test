@echo off
REM 用本地 HTTP 服务打开 Allure（不要双击 index.html，会 500 Failed to fetch）
cd /d "%~dp0.."
set DIR=reports\last\allure-results
if exist "reports\last\allure-report\index.html" (
  echo 使用 allure open 打开报告目录...
  allure open reports\last\allure-report
) else if exist "%DIR%" (
  echo 使用 allure serve 打开原始结果...
  allure serve %DIR%
) else (
  echo 未找到报告，请先执行: python run_cli.py --suite smoke
  exit /b 1
)
