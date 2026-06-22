# 开发环境说明

## 原则

**所有 Python 依赖必须安装在 `backend/.venv` 中，禁止在系统全局环境执行 `pip install`。**

详细操作见 **[operations.md](operations.md)**（含虚拟环境创建、激活、退出、启动服务全流程）。

---

## 虚拟环境是什么？

本项目在 `backend` 目录下使用 Python 标准库 `venv` 创建独立环境文件夹 `.venv`：

- 依赖包装在 `.venv\Lib\site-packages` 中；
- 与系统及其他项目的 Python 包互不干扰；
- 删除 `.venv` 文件夹即可完全卸载本项目依赖。

---

## 创建虚拟环境

在 `subjective-grading/backend` 下：

```powershell
python -m venv .venv
```

或使用一键脚本（推荐，会同时安装依赖）：

```powershell
.\setup.ps1
```

---

## 激活虚拟环境

### PowerShell

```powershell
cd subjective-grading\backend
.\.venv\Scripts\Activate.ps1
```

成功标志：命令行前出现 **`(.venv)`**。

### CMD

```cmd
cd subjective-grading\backend
.venv\Scripts\activate.bat
```

### 退出

```powershell
deactivate
```

---

## 在 venv 内安装依赖

**必须先激活**，或使用 `.\setup.ps1` / 显式路径：

```powershell
# 已激活 (.venv) 时
python -m pip install -r requirements.txt

# 未激活时（仍只装进 venv）
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

---

## 验证是否在虚拟环境中

```powershell
python -c "import sys; print(sys.executable)"
python -c "import sys; print(sys.prefix)"
```

`executable` / `prefix` 路径中应包含：

`subjective-grading\backend\.venv`

---

## 推荐日常命令

```powershell
.\setup.ps1    # 首次或依赖变更
.\run.ps1      # 启动 API（自动用 venv）
.\test.ps1     # 测试（自动用 venv）
```

---

## 请勿使用

```powershell
# 错误：未激活 venv 时直接 pip（会装到系统或用户目录）
pip install -r requirements.txt

# 错误
pip install --user fastapi
```

---

## 前端（Node）依赖说明

前端**没有** Python 式的 `venv`，在 `frontend` 目录执行 `npm install` 即可：

- 依赖落在 **`frontend/node_modules/`**（项目本地，已写入 `.gitignore`）
- **不要**用 `npm install -g` 安装 Vue、Element Plus 等项目依赖
- 与 `backend/.venv` 完全分开，互不影响

可选：用 [nvm](https://github.com/nvm-sh/nvm) 管理 Node 版本（类似「为 Node 选版本」，不是 Python venv）。

## Docker

使用 `docker compose` 时，依赖安装在容器内，与宿主机 `.venv` 无关。
