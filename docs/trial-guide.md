# 系统试用全流程指南

本文档说明从零到完成一次**批量导入 → 自动评阅 → 查看成绩**的完整试用路径，适用于毕设演示、验收与自学。

**预计耗时**：首次约 30～60 分钟（含模型下载）；之后每次试用约 5～10 分钟。

---

## 一、试用前你将完成什么

| 步骤 | 结果 |
|------|------|
| 环境配置 | 后端 `.venv`、前端 `node_modules` 就绪 |
| 启动服务 | 后端 API + 教师 Web 页面可访问 |
| 登录 | 以教师身份进入系统 |
| 批量导入 | 上传多份 `学号_姓名.docx`，解析预览并确认入库 |
| 自动评阅 | 基于语义相似度生成各题得分与反馈 |
| 查看成绩 | 按学生查看总分与各题明细 |

---

## 二、环境要求

| 软件 | 版本建议 |
|------|----------|
| Python | 3.10+（已加入 PATH） |
| Node.js | 18+（用于前端） |
| 操作系统 | Windows 10/11（本文命令为 PowerShell） |
| 网络 | 首次评阅需下载句向量模型（约百余 MB） |

**重要**：Python 依赖只安装在 `backend/.venv`，不要在本机全局执行 `pip install`。

---

## 三、一次性配置（首次必做）

### 3.1 后端：虚拟环境 + 依赖 + 样例文件

打开 **PowerShell**，执行：

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
```

若无法运行脚本，先执行（仅需一次）：

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

一键配置：

```powershell
.\setup.ps1
```

成功后将生成：

- `backend/.venv/` — Python 虚拟环境  
- `subjective-grading/templates/answer_template.docx` — 官方答卷模板  
- `subjective-grading/samples/` — 测试用 docx 样例  

### 3.2 评阅模型依赖（阶段 5，首次评阅前必装）

在 **同一 venv** 中安装（若 `setup.ps1` 已包含可跳过）：

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install sentence-transformers numpy
deactivate
```

### 3.3 前端：Node 依赖

前端**不使用 Python 的 `.venv`**，但也**不是**把包装进系统全局环境。

在 `frontend` 目录执行 `npm install` 时，依赖会安装到本项目下的 **`frontend/node_modules/`**（项目本地），只给这个前端工程使用，与后端的 `backend/.venv` 相互独立。

| 对比 | 后端 Python | 前端 Node |
|------|-------------|-----------|
| 隔离方式 | `backend/.venv` 虚拟环境 | `frontend/node_modules` 项目本地目录 |
| 安装命令 | `.\setup.ps1` 或 venv 内 `pip install` | 在 `frontend` 下 `npm install` |
| 避免 | 未激活 venv 时全局 `pip install` | **`npm install -g` 安装项目依赖**（不要这样做） |

另开 PowerShell：

```powershell
cd D:\code\Iot_Practice\subjective-grading\frontend
npm install
```

若较慢，可切换镜像：

```powershell
npm config set registry https://registry.npmmirror.com
npm install
```

### 3.4 自检（可选）

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\test.ps1
```

应显示 **7 passed**。

---

## 四、每次试用：启动服务

需要 **两个终端** 同时运行。

### 终端 1 — 后端 API

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\run.ps1
```

**为何不用先 `Activate.ps1`？**  
`run.ps1` 内部会固定调用 **`.venv\Scripts\python.exe`** 来启动 uvicorn，等价于「已用虚拟环境里的 Python」，不会误用系统 Python。因此**不必**先执行 `.\.venv\Scripts\Activate.ps1` 再敲命令。

若提示「未找到 .venv」，请先运行 `.\setup.ps1` 创建虚拟环境。

**等价的手动方式**（需要先激活 venv）：

```powershell
.\.venv\Scripts\Activate.ps1    # 提示符前出现 (.venv)
python -m uvicorn app.main:app --reload --port 8000
deactivate
```

看到 `Uvicorn running on http://127.0.0.1:8000` 即成功。

- 接口文档：http://127.0.0.1:8000/docs  
- 健康检查：http://127.0.0.1:8000/health  

### 终端 2 — 前端页面

```powershell
cd D:\code\Iot_Practice\subjective-grading\frontend
npm run dev
```

浏览器访问：**http://127.0.0.1:5173**

---

## 五、Web 端完整试用流程

### 步骤 1：登录或注册

1. 打开 http://127.0.0.1:5173（未登录时自动进入登录页）  
2. **新用户**：点击右上角 **「注册」**，填写用户名、姓名、密码后注册，再返回登录  
3. **已有账号**：输入用户名与密码登录（种子教师账号：`teacher` / `teacher123`，仅用于本地试用）  

> 每位教师登录后**仅能看到自己创建的试卷评阅**及对应导入/成绩，与其他教师数据隔离。  
> 系统首次启动时会为种子教师 `teacher` 创建示例试卷与学生数据；新注册教师需自行创建试卷并导入答卷。

---

### 步骤 2：创建或编辑试卷评阅（推荐）

1. 点击左侧 **「创建试卷评阅」**（或试卷列表右上角同名按钮）  
2. 填写 **评阅名称**  
3. 上传 **试卷规格 Word**（含试卷总分、题号、题干、标准答案），可先 [下载模板](../templates/paper_spec_template.docx) 或参考 [paper-spec-docx-spec.md](paper-spec-docx-spec.md)  
4. 点击 **「解析并预览」**，在下方卡片中微调题干、分值、标准答案  
5. 点击 **「创建试卷并开始评阅流程」** 或 **「保存修改」**  

测试文件：`test/paper-spec/计算机网络期中_试卷规格.docx`（运行 `python -m scripts.create_test_data` 生成）。

已有种子试卷时，可在 **试卷列表** 点击 **「编辑试卷」**；重新上传 Word 会覆盖当前题目列表（需确认）。

---

### 步骤 3：查看试卷（可选）

1. 点击左侧 **「试卷列表」**  
2. 应看到试卷：**计算机网络期中简答**（ID 一般为 `1`）  
3. 展开可查看题号、题干、满分（两题各 50 分，合计 100）  

---

### 步骤 4：准备答卷文件

答卷须符合以下规范（详见 [file-naming-spec.md](file-naming-spec.md)、[answer-body-spec.md](answer-body-spec.md)）：

**文件名（身份来源，必填格式）**

```text
学号_姓名.docx
```

示例：`20210001_张三.docx`

**正文（仅题号 + 答案，不写学号姓名）**

```text
【1】
TCP三次握手：客户端发SYN，服务器回复SYN+ACK，客户端发ACK。

【2】
死锁是进程互相等待资源。条件：互斥、占有且等待、不可抢占、循环等待。
```

**试用可直接使用分类测试数据**（`subjective-grading/test/`，详见 [test/README.md](../test/README.md)）：

| 目录 | 说明 |
|------|------|
| `test/paper-spec/` | 教师试卷规格 Word |
| `test/submissions/normal/` | 正常答卷 |
| `test/submissions/high-score/` | 接近标答（高分演示） |
| `test/submissions/partial/` | 缺题 |
| `test/submissions/invalid-*` | 各类失败/告警场景 |

重新生成：`backend` 下执行 `python -m scripts.create_test_data`。

**历史样例**（`subjective-grading/samples/`，与 test 部分重叠）：

| 文件 | 说明 |
|------|------|
| `20210001_张三.docx` | 正常答卷，两题完整 |
| `20210002_李四_缺第2题.docx` | 缺少第 2 题 |
| `20210003_王五_错题号99.docx` | 含无效题号 99 |
| `99999999_不存在.docx` | 学号不在系统中（应失败） |
| `张三.docx` | 文件名不合法（应失败） |

也可在导入页点击 **「下载答卷模板」** 获取空白模板后自行填写。

---

### 步骤 5：批量导入答卷

1. 点击左侧 **「批量导入答卷」**  
2. **选择试卷**：下拉选「计算机网络期中简答」  
3. **选择文件**：点击上传区或拖拽，多选 `samples` 下多个 `.docx`  
4. 点击 **「上传并解析」**  
5. 等待几秒～1 分钟，页面自动刷新解析状态  

**预览表说明**

| 列 | 含义 |
|----|------|
| 文件名 | 上传的 docx 名 |
| 学号 / 姓名 | 从文件名解析 |
| 状态 | `parsed` 成功 / `parse_failed` 失败 |
| 有效题数 | 成功匹配试卷题号的题目数 |
| 错误/警告 | 如 `STUDENT_NOT_FOUND`、`INVALID_FILENAME`、缺题警告 |

**预期现象（使用自带 samples）**

- `20210001_张三.docx`、`20210002_李四_缺第2题.docx` → 成功  
- `99999999_不存在.docx` → 学号不存在  
- `张三.docx` → 文件名不合法  

6. 确认无误后，点击 **「确认导入（仅成功项）」**  
7. 提示导入学生数量后即写入数据库  

---

### 步骤 6：自动评阅

1. 点击左侧 **「成绩与评阅」**  
2. 选择同一份试卷  
3. 点击 **「开始自动评阅」**  

**注意**

- **首次评阅**会下载模型 `BAAI/bge-small-zh-v1.5`，可能需 **5～15 分钟**（视网络而定），请耐心等待勿关闭后端终端。  
- 评阅在 CPU 上运行，无 GPU 亦可。  
- 完成后会提示评阅条数。  

4. 点击 **「刷新」** 或等待页面自动加载成绩表  

---

### 步骤 7：查看成绩

在成绩表中：

1. 每行一名学生：**学号、姓名、总分 / 满分**  
2. 点击行左侧 **展开** 查看各题：  
   - 题干摘要、作答摘要  
   - **相似度**（0～1，越高越接近参考答案）  
   - **得分 / 满分**  
   - **文字反馈**（如「与参考答案语义高度一致」）  

**参考理解**

| 相似度大致范围 | 含义 |
|----------------|------|
| ≥ 0.85 | 与参考答案很接近，得分高 |
| 0.70～0.85 | 基本相关，可能漏要点 |
| 0.55～0.70 | 部分相关 |
| &lt; 0.55 | 相关性低，建议人工复核 |

---

### 步骤 8：结束试用

- 前端终端：`Ctrl + C`  
- 后端终端：`Ctrl + C`  

数据保存在 `subjective-grading/data/grading.db`，下次启动仍保留（除非删除该文件）。

---

## 六、流程总览图

```mermaid
flowchart TD
    A[setup.ps1 首次配置] --> B[run.ps1 启动后端]
    A --> C[npm run dev 启动前端]
    B --> D[教师登录 teacher]
    C --> D
    D --> E[批量上传 学号_姓名.docx]
    E --> F[解析预览]
    F --> G[确认导入]
    G --> H[成绩页 开始自动评阅]
    H --> I[查看总分与各题反馈]
```

---

## 七、备用：仅用 Swagger 试用（不用 Web）

后端启动后打开 http://127.0.0.1:8000/docs ，按顺序操作：

| 序号 | 接口 | 说明 |
|------|------|------|
| 1 | `POST /api/auth/login` | body: `{"username":"teacher","password":"teacher123"}`，复制 `access_token` |
| 2 | Authorize | 填入 `Bearer <token>` |
| 3 | `GET /api/papers` | 记下试卷 `id`（通常 1） |
| 4 | `POST /api/import-jobs` | `paper_id` + 多文件 `files` |
| 5 | `GET /api/import-jobs/{id}` | 轮询至 `preview_ready` |
| 6 | `POST /api/import-jobs/{id}/confirm` | 确认入库 |
| 7 | `POST /api/papers/{id}/grade?sync=true` | 同步评阅（耗时长） |
| 8 | `GET /api/papers/{id}/results` | 查看 JSON 成绩 |

---

## 八、命令行快速验证解析（可选）

不启动 Web，仅测试 docx 解析：

```powershell
cd D:\code\Iot_Practice\subjective-grading\backend
.\.venv\Scripts\Activate.ps1
python -m scripts.parse_docx ..\samples\20210001_张三.docx
```

应输出 JSON：学号、姓名、各题号及校验状态。

---

## 九、默认账号与种子数据

| 角色 | 用户名 | 密码 | 学号 |
|------|--------|------|------|
| 教师 | teacher | teacher123 | — |
| 学生 | student01 | student123 | 20210001 |
| 学生 | student02 | student123 | 20210002 |
| 学生 | student03 | student123 | 20210003 |

导入答卷时，**文件名中的学号**须与上表学生学号一致（如 `20210001_张三.docx`）。

---

## 十、常见问题

| 现象 | 处理 |
|------|------|
| 前端打不开 API | 确认后端 `run.ps1` 已启动；前端依赖 Vite 代理 `/api` |
| `npm run dev` 报错 | 在 `frontend` 目录重新 `npm install` |
| 评阅一直失败 / 无 numpy | venv 内执行 `pip install sentence-transformers numpy` |
| 连接 huggingface 超时 | 启动前设置 `$env:HF_ENDPOINT="https://hf-mirror.com"` 或本地放置模型 |
| 编辑试卷保存失败 | 已有学生答卷时不能删除题号；修改题干/标答/分值应可保存 |
| 缺题显示「未评阅」 | 未提交题按 0 分计，状态为「0分」；需先执行自动评阅 |
| 首次评阅很慢 | 正常，等待模型下载完成 |
| `STUDENT_NOT_FOUND` | 检查文件名为 `学号_姓名.docx` 且学号已在系统中 |
| `INVALID_FILENAME` | 文件名必须含一个 `_`，且以 `.docx` 结尾 |
| 脚本无法执行 | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| 启动报 `bcrypt` / `passlib` / `password cannot be longer than 72 bytes` | venv 内执行：`pip install "bcrypt>=4.0,<5"` 后重启；或重新 `.\setup.ps1` |

---

## 十一、相关文档

- [operations.md](operations.md) — 环境与虚拟环境详细说明  
- [dev-environment.md](dev-environment.md) — 开发规范  
- [file-naming-spec.md](file-naming-spec.md) — 文件命名  
- [answer-body-spec.md](answer-body-spec.md) — 正文格式  

---

## 十二、试用检查清单（答辩前勾选）

- [ ] `backend` 下 `.\setup.ps1` 已成功  
- [ ] `.\test.ps1` 全部通过  
- [ ] 后端 `.\run.ps1`、前端 `npm run dev` 同时运行  
- [ ] 能登录教师账号  
- [ ] 能批量上传并确认导入  
- [ ] 能完成自动评阅并看到成绩  
- [ ] 能解释文件名规则与相似度含义  
