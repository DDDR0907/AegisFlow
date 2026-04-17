# 架构说明

## 后端

- `app/main.py`: FastAPI 入口，注册所有 REST / WebSocket 路由。
- `app/models/*`: `Target`、`Credential`、`Scan`、`Finding` 四个核心实体。
- `app/services/scanner.py`: 负责路由发现、响应头与内容分析、表单安全验证、结果归一化。
- `app/workers/scan_worker.py`: 扫描异步执行入口，负责子进程调度与报告生成。
- `app/services/reporting.py`: Jinja2 HTML 报告与 ReportLab PDF 输出。
- `requirements-playwright.txt`: 交互式登录录制的可选依赖，避免基础安装受 Python / greenlet 兼容影响。

## 前端

- 六个页面覆盖启动页、目标管理、创建扫描、扫描详情、漏洞详情、凭据与设置。
- WebSocket 订阅扫描状态，完成后回拉完整数据。
- 所有文本默认中文，报告支持中英文模板切换。

## 数据流

1. 用户创建目标。
2. 用户保存 session storageState。
3. 用户创建扫描任务。
4. 后端写入 `scans` 表并启动 worker。
5. worker 扫描、写入 `findings`、产出原始 artifacts 与报告。
6. 前端展示结果并支持误报标记与报告下载。
