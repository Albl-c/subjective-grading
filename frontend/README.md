# 前端（Vue 3）

教师端：登录、试卷列表、批量导入 Word 答卷。

## 环境

- Node.js 18+
- 后端需先启动：`../backend/run.ps1`

## 安装与启动

```powershell
cd subjective-grading\frontend
npm install
npm run dev
```

浏览器访问：http://127.0.0.1:5173

默认教师账号：`teacher` / `teacher123`

完整试用步骤见 [../docs/trial-guide.md](../docs/trial-guide.md)。

## 说明

- 开发时 Vite 将 `/api` 代理到 `http://127.0.0.1:8000`
- 生产构建：`npm run build`，产物在 `dist/`
