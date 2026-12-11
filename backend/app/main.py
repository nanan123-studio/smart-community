import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.docs import get_swagger_ui_html
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.api import admin, auth, evaluations, requests
from app.core.config import PROJECT_ROOT, Settings, get_settings
from app.db.session import create_db_engine, create_session_factory
from app.schemas.contracts import HealthOut

logger = logging.getLogger("smart_community")


def create_app(settings: Settings | None = None, session_factory=None) -> FastAPI:
    settings = settings or get_settings()
    app = FastAPI(title="智慧社区统一 API", version="1.0.0", description="本地演示系统；演示身份核验并非正式实名认证。", docs_url=None, redoc_url=None)
    app.state.settings = settings
    if session_factory is None:
        app.state.engine = create_db_engine(settings.database_url)
        session_factory = create_session_factory(app.state.engine)
    app.state.session_factory = session_factory
    app.add_middleware(CORSMiddleware, allow_origins=["http://127.0.0.1:5173", "http://localhost:5173", "http://127.0.0.1:5174", "http://localhost:5174"],
                       allow_credentials=True, allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"], allow_headers=["Authorization", "Content-Type"])

    @app.exception_handler(StarletteHTTPException)
    async def http_error(request: Request, exc: StarletteHTTPException):
        return JSONResponse(status_code=exc.status_code, content={"error": {"code": f"HTTP_{exc.status_code}", "message": str(exc.detail), "details": None}}, headers=exc.headers)

    @app.exception_handler(RequestValidationError)
    async def validation_error(request: Request, exc: RequestValidationError):
        details = [{"field": ".".join(str(p) for p in error["loc"]), "message": error["msg"], "type": error["type"]} for error in exc.errors()]
        return JSONResponse(status_code=422, content={"error": {"code": "VALIDATION_ERROR", "message": "输入内容有误，请检查后重试", "details": details}})

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, exc: Exception):
        logger.exception("Unexpected API failure")
        return JSONResponse(status_code=500, content={"error": {"code": "INTERNAL_ERROR", "message": "服务暂时不可用，请稍后重试", "details": None}})

    @app.get("/api/v1/health", response_model=HealthOut, tags=["系统"])
    def health():
        return {"status": "ok", "service": "smart-community", "demo_enabled": settings.demo_enabled}

    # Local Swagger assets avoid runtime dependence on third-party CDNs.
    docs_assets = PROJECT_ROOT / "node_modules" / "swagger-ui-dist"
    allowed_assets = {"swagger-ui-bundle.js", "swagger-ui.css", "favicon-32x32.png"}

    @app.get("/_docs-assets/{filename}", include_in_schema=False)
    def docs_asset(filename: str):
        path = docs_assets / filename
        if filename not in allowed_assets or not path.is_file():
            raise HTTPException(404, "文档资源不存在")
        return FileResponse(path)

    @app.get("/docs", include_in_schema=False)
    def docs():
        if not all((docs_assets / name).is_file() for name in allowed_assets):
            return HTMLResponse("<h1>API 文档资源尚未安装</h1><p>请在项目根目录执行 npm.cmd install，然后刷新此页面。</p><p><a href='/openapi.json'>查看 OpenAPI JSON</a></p>", status_code=503)
        return get_swagger_ui_html(openapi_url=app.openapi_url, title=app.title + " - Swagger UI",
                                   swagger_js_url="/_docs-assets/swagger-ui-bundle.js", swagger_css_url="/_docs-assets/swagger-ui.css",
                                   swagger_favicon_url="/_docs-assets/favicon-32x32.png", swagger_ui_parameters={"validatorUrl": None})

    app.include_router(auth.router, prefix="/api/v1", tags=["演示认证与社区"])
    app.include_router(requests.router, prefix="/api/v1")
    app.include_router(evaluations.router, prefix="/api/v1")
    app.include_router(admin.router, prefix="/api/v1")
    return app


app = create_app()
