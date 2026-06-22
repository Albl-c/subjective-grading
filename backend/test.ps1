# 在虚拟环境中运行 pytest
$ErrorActionPreference = "Stop"
$VenvPython = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"

if (-not (Test-Path $VenvPython)) {
    Write-Host "未找到 .venv，请先运行: .\setup.ps1" -ForegroundColor Red
    exit 1
}

Set-Location $PSScriptRoot
& $VenvPython -m pytest tests/ -v @args
