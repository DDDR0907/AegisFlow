# 授权 Web 安全扫描器

一个面向“已授权 Web 资产”的单机扫描平台，提供 FastAPI 后端、React 前端、扫描 worker、会话录制、HTML/PDF 报告和修复导向漏洞视图。

## 功能范围

- Web 优先的资产发现、路由爬取与基础指纹识别
- TLS / 安全头 / Cookie / CORS / 目录暴露检查
- 登录态会话保存与 Authenticated Deep 扫描
- 非破坏性输入点验证，仅主动探测安全方法与安全可重放表单
- 脱敏证据展示、误报标记、HTML / PDF 报告导出

## 目录结构

```text
backend/   FastAPI、SQLAlchemy、扫描与报告逻辑
frontend/  Vite + React + Ant Design 界面
data/      SQLite 数据库、扫描产物、报告输出
docs/      架构说明
```

## 本地运行

### 后端

```powershell
cd backend
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

如果你需要交互式 Playwright 登录录制，再额外执行：

```powershell
pip install -r requirements-playwright.txt
playwright install chromium
```

如果你已经按当前仓库方式把依赖装到了 `backend/.deps`，也可以直接用：

```powershell
$env:PYTHONPATH='backend;backend\.deps'
py -3 -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000
```

### 前端

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

## 一键启动

项目根目录已经提供了 PowerShell 启动脚本：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\start-dev.ps1
```

在 Windows 本地环境里，更推荐直接使用：

```powershell
.\scripts\start-dev.cmd
```

启动后访问：

- 前端：`http://127.0.0.1:5173`
- 后端 OpenAPI：`http://127.0.0.1:8000/docs`
- 健康检查：`http://127.0.0.1:8000/api/health`

日志目录：

- `data/logs/backend.out.log`
- `data/logs/backend.err.log`
- `data/logs/frontend.out.log`
- `data/logs/frontend.err.log`

停止服务：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\stop-dev.ps1
```

或使用：

```powershell
.\scripts\stop-dev.cmd
```

### Docker Compose

```powershell
docker compose up --build
```

## 使用说明

1. 在“目标管理”中创建授权目标，定义 scope 与写操作 allowlist。
2. 在“凭据与设置”中导入或录制 Playwright `storageState`。
3. 在“创建扫描”页面选择 `Recon`、`Safe Deep` 或 `Authenticated Deep`。
4. 在“扫描详情”中查看阶段进度、风险分布、发现与证据。
5. 导出 HTML / PDF 报告并按修复建议复测。

## 安全边界

- 仅可扫描你拥有或已授权的目标。
- 默认不会主动提交未明确允许的写操作。
- 不提供漏洞利用、横向移动、爆破或分布式扫描能力。
