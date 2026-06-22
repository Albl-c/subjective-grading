# 仅在项目虚拟环境 .venv 中安装依赖，不使用系统全局 pip。
$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
$VenvDir = Join-Path $Root ".venv"
$VenvPython = Join-Path $VenvDir "Scripts\python.exe"
$VenvPip = Join-Path $VenvDir "Scripts\pip.exe"

Write-Host "==> 主观题评阅后端环境配置（仅 .venv）" -ForegroundColor Cyan

if (-not (Test-Path $VenvPython)) {
    Write-Host "创建虚拟环境: $VenvDir"
    python -m venv $VenvDir
    if (-not (Test-Path $VenvPython)) {
        throw "虚拟环境创建失败，请确认已安装 Python 3.10+"
    }
} else {
    Write-Host "虚拟环境已存在: $VenvDir"
}

Write-Host "升级 pip（venv 内）..."
& $VenvPython -m pip install --upgrade pip

Write-Host "安装 requirements.txt（venv 内）..."
& $VenvPython -m pip install -r (Join-Path $Root "requirements.txt")

Write-Host "生成模板与样例 docx..."
& $VenvPython -m scripts.create_samples

Write-Host ""
Write-Host "完成。后续请先激活虚拟环境再运行命令：" -ForegroundColor Green
Write-Host "  .\.venv\Scripts\Activate.ps1"
Write-Host "  uvicorn app.main:app --reload --port 8000"
Write-Host ""
Write-Host "或直接: .\run.ps1" -ForegroundColor Green
