# 后端

**依赖只安装在 `backend/.venv`，请勿在未激活 venv 时使用全局 `pip install`。**

## 一键命令

在 **本目录**（`subjective-grading/backend`）打开 PowerShell：

```powershell
.\setup.ps1    # 首次：创建 .venv + 安装依赖 + 生成样例
.\run.ps1      # 启动 API → http://127.0.0.1:8000/docs
.\test.ps1     # 运行 pytest
```

## 虚拟环境手动操作

```powershell
# 创建（若尚未有 .venv）
python -m venv .venv

# 激活（PowerShell）
.\.venv\Scripts\Activate.ps1

# 安装依赖（须在激活后，或见下方不激活写法）
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m scripts.create_samples

# 启动
python -m uvicorn app.main:app --reload --port 8000

# 退出虚拟环境
deactivate
```

不激活时，用 venv 内 Python 直接执行：

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
```

## 详细文档

- [../docs/operations.md](../docs/operations.md) — 完整操作手册
- [../docs/dev-environment.md](../docs/dev-environment.md) — 环境说明
