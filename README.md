# 智慧社区综合服务平台 V1.0 · 第一阶段

本项目提供居民端浏览器预览、社区运营管理网页、统一 FastAPI 后台，以及待微信开发者工具验证的原生小程序工程。报修、送餐、居民审核和工单进度使用同一个本地 SQLite 数据库。

**这是仅供本机开发的演示系统。** 演示账号无需密码，演示身份核验不是正式实名认证。请只使用虚构资料，不要输入真实身份证、手机号或人脸信息，也不要将本项目直接开放到局域网或互联网。

## 当前机器快速启动

本次交付已在当前项目内创建 Python 3.12 虚拟环境、安装局部依赖、执行数据库迁移和演示数据初始化。若这些文件仍在，可按顺序双击：

1. `scripts/start-backend.bat`
2. `scripts/start-resident.bat`
3. `scripts/start-admin.bat`

保持三个窗口打开，然后在浏览器访问：

| 服务 | 地址 |
| --- | --- |
| 居民端浏览器预览 | http://127.0.0.1:5173 |
| 社区管理端 | http://127.0.0.1:5174 |
| 后台健康检查 | http://127.0.0.1:8000/api/v1/health |
| API 交互文档 | http://127.0.0.1:8000/docs |

关闭服务时，在各窗口按 `Ctrl+C`，或关闭相应窗口。SQLite 数据不会因此删除。若端口已被占用，先确认已有服务是否已经启动；不要重复双击启动脚本。

## 首次在新环境安装与初始化

在 VS Code 中打开本项目根目录，打开 PowerShell 终端，依次执行。以下依赖仅安装到项目虚拟环境和本项目的 `node_modules`，不修改系统 PowerShell 执行策略：

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --no-cache-dir -r backend\requirements-lock.txt
npm.cmd install --cache .npm-cache --no-audit --no-fund
if (!(Test-Path .env)) { Copy-Item .env.example .env }
```

然后执行数据库迁移和演示数据初始化：

```powershell
Set-Location backend
..\.venv\Scripts\python.exe -m alembic -c alembic.ini upgrade head
..\.venv\Scripts\python.exe -m app.seed
Set-Location ..
```

初始化可重复执行，不会清空已有数据库或重复创建同编号的演示记录。`requirements-lock.txt` 记录本次 Windows/Python 3.12 验证过的 Python 版本；Node 依赖由 `package-lock.json` 锁定。网络下载失败时请先检查现有网络或稍后重试，本项目不会更改代理或安全设置。

## 演示账号与体验流程

| 账号 | 用途 |
| --- | --- |
| `resident_a` | 演示一社区居民，演示核验和审核均已通过。 |
| `resident_pending` | 演示一社区居民，社区审核待处理。 |
| `resident_b` | 演示二社区居民，演示核验和审核均已通过。 |
| `manager_a` | 演示一社区管理员。 |
| `manager_b` | 演示二社区管理员。 |

1. 打开居民端，选择“居民演示登录”，用 `resident_a` 登录。
2. 进入“日常报修”，填写虚构位置、标题和问题描述并提交，记下生成的演示工单编号。
3. 打开管理端，用 `manager_a` 登录，在“报修管理”中找到该工单，依次点击“接单”“开始处理”“完成”，完成时填写演示处理说明。
4. 回到居民端“我的申请”并打开该工单，可查看最新状态和处理记录。
5. 在居民端“送餐服务”填写虚构需求、份数、地址和时间；在管理端“送餐管理”按相同方式处理。
6. 如需体验注册，在居民端创建新演示账号、记下自动生成的账号编号并完成“演示身份核验”；随后用对应社区的管理员账号在“居民管理”中审核。未核验或未审核时不能提交工单。

当前数据库包含初始化数据和本次验收产生的虚构演示记录。全部工单带有 `DEMO-` 编号和演示标记。

## 检查和常见问题

```powershell
# 在项目根目录
npm.cmd run build:resident
npm.cmd run build:admin
npm.cmd run check:miniapp

# 后端测试；需先进入 backend
Set-Location backend
..\.venv\Scripts\python.exe -m pytest -q tests
Set-Location ..

# 三个服务已启动后，运行 Chrome/Playwright 浏览器验收
npm.cmd run test:browser
```

- PowerShell 提示 `npm.ps1` 被禁止：使用上面所示的 `npm.cmd`，不需要修改执行策略。
- `py -m pip` 提示缺少 pip：本机 `py` 默认可能是 Python 3.13，请使用 `py -3.12` 创建环境，并始终调用 `.venv\Scripts\python.exe`。
- 页面提示连接后台失败：先确认后台窗口正在运行，再访问健康检查地址；如 8000、5173 或 5174 已被占用，检查占用进程后再决定如何处理。
- 审核通过后仍不能提交：分别检查演示身份核验和社区审核，两项均需通过；点击“刷新审核状态”。
- 浏览器测试找不到浏览器：当前 Windows 环境优先使用已安装的 Chrome，找不到时尝试 Edge；其他环境可设置当前进程的 `PLAYWRIGHT_EXECUTABLE_PATH` 指向已有兼容浏览器，或根据 Playwright 文档准备浏览器。
- 微信原生工程位于 `miniapp/`，AppID 尚未配置。TypeScript 和页面文件检查通过不代表原生编译、微信登录、模拟器或真机测试通过。详细限制见[本地运行指南](docs/本地运行指南.md)。

详细设计、验收及后续计划见 [docs](docs/)。
