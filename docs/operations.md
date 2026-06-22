# 操作手册

本文说明从零配置到日常使用的完整流程。**所有 Python 依赖只安装在 `backend/.venv` 中，不要在本机全局执行 `pip install`。**

---

## 一、前置条件

1. 已安装 **Python 3.10 及以上**（推荐 3.11 / 3.13）。
2. 安装时勾选 **「Add Python to PATH」**。
3. 在终端可执行：

```powershell
python --version
```

应显示类似 `Python 3.13.x`。

---

## 二、首次配置（只需做一次）

### 步骤 1：进入后端目录

在 **PowerShell** 中执行（路径按你的仓库位置调整）：

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
```

### 步骤 2：创建虚拟环境并安装依赖

**方式 A：一键脚本（推荐）**

```powershell
.\setup.ps1
```

脚本会自动完成：

1. 在 `backend` 下创建 `.venv` 文件夹；
2. 用 **虚拟环境内的 pip** 安装 `requirements.txt`；
3. 生成 `templates/answer_template.docx` 与 `samples/` 测试样例。

若提示「无法运行脚本」，先执行（仅当前用户、仅需一次）：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

然后再运行 `.\setup.ps1`。

**方式 B：手动逐步执行**

```powershell
# 1. 创建虚拟环境（在 backend 目录下生成 .venv 文件夹）
python -m venv .venv

# 2. 激活虚拟环境（见下一节）
.\.venv\Scripts\Activate.ps1

# 3. 在 venv 内升级 pip 并安装依赖
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

# 4. 生成模板与样例
python -m scripts.create_samples
```

### 步骤 3：确认虚拟环境已生效

激活后，命令行提示符前应出现 **`(.venv)`**，例如：

```text
(.venv) PS D:\code\Iot_Practice\subjective-grading\backend>
```

也可执行：

```powershell
python -c "import sys; print(sys.executable)"
```

正确输出应包含：

```text
...\subjective-grading\backend\.venv\Scripts\python.exe
```

---

## 三、虚拟环境：激活、使用、退出

虚拟环境目录：`subjective-grading/backend/.venv`

### 3.1 PowerShell 中激活（常用）

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\.venv\Scripts\Activate.ps1
```

激活成功后：

- 提示符前显示 `(.venv)`；
- 此时执行的 `python`、`pip` 均指向 `.venv`，**不会**修改系统 Python。

### 3.2 CMD（命令提示符）中激活

```cmd
cd /d D:\code\Iot_Practice\subjective-grading\backend
.venv\Scripts\activate.bat
```

### 3.3 退出虚拟环境

在已激活的终端中执行：

```powershell
deactivate
```

`(.venv)` 消失，后续 `python` 恢复为系统解释器。

### 3.4 不激活也能运行（脚本方式）

若不想手动激活，可直接使用脚本（内部自动调用 `.venv` 里的 Python）：

| 脚本 | 作用 |
|------|------|
| `.\setup.ps1` | 创建 venv + 安装依赖 |
| `.\run.ps1` | 启动 API 服务 |
| `.\test.ps1` | 运行单元测试 |

或显式指定解释器（**无需 activate**）：

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000
.\.venv\Scripts\python.exe -m pytest tests/ -v
```

---

## 四、日常启动服务

### 方式 A：使用 run.ps1（推荐）

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\run.ps1
```

### 方式 B：先激活 venv 再启动

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

### 访问

- 接口文档（Swagger）：http://127.0.0.1:8000/docs
- 健康检查：http://127.0.0.1:8000/health

### 停止服务

在运行 uvicorn 的终端按 **`Ctrl + C`**。

---

## 五、启动 Web 前端（教师界面）

需 **Node.js 18+**。前端依赖装在 `frontend/node_modules`，与 Python 虚拟环境无关。

### 5.1 首次安装前端依赖

```powershell
cd D:\code\Iot_Practice\subjective-grading\frontend
npm install
```

### 5.2 同时运行后端与前端

**终端 1 — 后端**（须先启动）：

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\run.ps1
```

**终端 2 — 前端**：

```powershell
cd D:\code\Iot_Practice\subjective-grading\frontend
npm run dev
```

### 5.3 访问与登录

- 前端页面：http://127.0.0.1:5173
- 教师账号：`teacher` / `teacher123`

### 5.4 Web 端批量导入流程

1. 登录后进入 **「批量导入答卷」**。
2. 选择试卷，拖拽或选择多个 `学号_姓名.docx`。
3. 点击 **「上传并解析」**，等待状态变为「可确认」或「部分失败」。
4. 在表格中检查学号、姓名、解析状态与错误信息。
5. 点击 **「确认导入」** 写入数据库。

也可在 **「试卷列表」** 中点击某试卷的「导入答卷」。

### 5.5 自动评阅（阶段 5）

1. 完成导入确认后，进入 **「成绩与评阅」**。
2. 选择试卷，点击 **「开始自动评阅」**（首次会下载 `bge-small-zh` 模型，仅安装在 `.venv` 内）。
3. 展开学生行可查看各题相似度、得分与反馈。

或在 Swagger 调用 `POST /api/papers/{id}/grade?sync=true`。

**安装评阅依赖**（若 setup 时未装）：

```powershell
cd subjective-grading\backend
.\.venv\Scripts\Activate.ps1
python -m pip install sentence-transformers numpy
```

---

## 六、运行测试

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\test.ps1
```

或激活 venv 后：

```powershell
pytest tests/ -v
```

---

## 七、命令行解析单个 docx（调试）

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\.venv\Scripts\Activate.ps1
python -m scripts.parse_docx ..\samples\20210001_张三.docx
```

---

## 八、在 Swagger 中试用批量导入

1. 启动服务（见第四节）。
2. 打开 http://127.0.0.1:8000/docs 。
3. **登录**：`POST /api/auth/login`
   - 教师：`teacher` / `teacher123`
   - 复制返回的 `access_token`。
4. 点击页面右上角 **Authorize**，填入：`Bearer <你的token>`。
5. **查看试卷**：`GET /api/papers`，记下 `id`（种子数据一般为 `1`）。
6. **批量上传**：`POST /api/import-jobs`
   - `paper_id`：填试卷 id
   - `files`：多选 `samples` 目录下的 `.docx`（文件名须为 `学号_姓名.docx`）
7. **查看解析结果**：`GET /api/import-jobs/{job_id}`，等待 `status` 为 `preview_ready`。
8. **确认入库**：`POST /api/import-jobs/{job_id}/confirm`。

---

## 九、依赖变更后如何重装

修改了 `requirements.txt` 后，在 **已激活的 venv** 中执行：

```powershell
python -m pip install -r requirements.txt
```

或重新运行：

```powershell
.\setup.ps1
```

---

## 十、常见问题

| 现象 | 处理 |
|------|------|
| `无法加载 Activate.ps1` | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `未找到 .venv` | 先执行 `.\setup.ps1` |
| `pip` 装到了系统环境 | 先 `Activate.ps1` 再装，或只用 `.\setup.ps1` |
| 端口 8000 被占用 | 换端口：`uvicorn app.main:app --reload --port 8001` |
| 上传报 `STUDENT_NOT_FOUND` | 确认文件名学号在系统用户表中（种子数据含 20210001 等） |
| 前端无法访问 API | 确认后端 `run.ps1` 已启动；前端通过 Vite 代理 `/api` |
| `npm install` 很慢 | 可使用 `npm config set registry https://registry.npmmirror.com` |

---

## 十一、目录与数据文件

| 路径 | 说明 |
|------|------|
| `backend/.venv/` | 虚拟环境（勿提交 Git） |
| `data/grading.db` | SQLite 数据库（首次启动后生成） |
| `uploads/` | 上传的原始 docx |
| `templates/` | 官方答卷模板 |
| `samples/` | 测试样例 docx |

更多规范见 [file-naming-spec.md](file-naming-spec.md)、[answer-body-spec.md](answer-body-spec.md)。
