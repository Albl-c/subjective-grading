# 主观题自动评阅系统

基于文本相似度的主观题评阅，支持 `学号_姓名.docx` 批量导入。

> **试用全流程（推荐先看）**：[docs/trial-guide.md](docs/trial-guide.md)  
> **环境与虚拟环境细节**：[docs/operations.md](docs/operations.md)

## 环境要求

- Python 3.10+
- **依赖仅安装在 `backend/.venv`，禁止在本机全局 `pip install`**

## 快速开始（Windows PowerShell）

### 1. 进入后端目录

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
```

（请按你本机实际路径修改。）

### 2. 首次配置：创建虚拟环境并安装依赖

```powershell
.\setup.ps1
```

若提示脚本无法执行，先运行：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. 启动 API

```powershell
.\run.ps1
```

浏览器打开：http://127.0.0.1:8000/docs

### 4. 运行测试（可选）

```powershell
.\test.ps1
```

### 5. 启动 Web 前端（阶段 4）

另开终端：

```powershell
cd D:\code\Iot_Practice\subjective-grading\frontend
npm install
npm run dev
```

访问 http://127.0.0.1:5173 ，使用 `teacher` / `teacher123` 登录。

### 6. 语义评阅（阶段 5）

导入确认后，在 **成绩与评阅** 页点击「开始自动评阅」。首次需下载句向量模型（CPU）。

```powershell
# 若缺少评阅库，在 venv 内执行：
.\.venv\Scripts\python.exe -m pip install sentence-transformers numpy
```

---

## 虚拟环境常用命令

虚拟环境路径：`backend/.venv`

| 操作 | 命令 |
|------|------|
| **激活**（PowerShell） | `.\.venv\Scripts\Activate.ps1` |
| **激活**（CMD） | `.venv\Scripts\activate.bat` |
| **退出** | `deactivate` |
| **确认已激活** | 提示符前有 `(.venv)`，或 `python -c "import sys; print(sys.executable)"` 路径含 `.venv` |

激活后再安装/运行，例如：

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
deactivate
```

不激活也可直接运行（推荐日常开发）：

```powershell
.\run.ps1
.\test.ps1
```

---

## 目录

| 目录 | 说明 |
|------|------|
| `backend/` | FastAPI、解析器、`.venv` |
| `frontend/` | Vue3 教师端（登录、批量导入） |
| `docs/` | 规范与 [操作手册](docs/operations.md) |
| `templates/`、`samples/` | 运行 `setup.ps1` 后生成 |

## 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 教师 | teacher | teacher123 |
| 学生 | student01 | student123（学号 20210001） |

## 答卷规范

- **文件名**：`{学号}_{姓名}.docx`，例 `20210001_张三.docx`
- **正文**：仅 `【题号】` + 答案，不写学号姓名

详见 [docs/file-naming-spec.md](docs/file-naming-spec.md)。

## 相关文档

- [试用全流程指南](docs/trial-guide.md)
- [操作手册（环境与命令）](docs/operations.md)
- [开发环境与 venv 说明](docs/dev-environment.md)
