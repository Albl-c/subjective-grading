# 使用虚拟环境中的 Python 启动 API，避免误用系统 Python。
$ErrorActionPreference = "Stop"
$VenvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Host "未找到 .venv，请先运行: .\setup.ps1" -ForegroundColor Red
    exit 1
}

Set-Location $PSScriptRoot
& $VenvPython -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
