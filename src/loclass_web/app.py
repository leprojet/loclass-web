from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from loclass_web.config import STATIC_DIR
from loclass_web.routes.pages import router as pages_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="loclass-web",
        description="Web interface for loclass and LDL documents.",
        version="0.1.0",
    )

    @app.get("/health", tags=["system"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    app.mount(
        "/static",
        StaticFiles(directory=str(STATIC_DIR)),
        name="static",
    )

    app.include_router(pages_router)

    return app


app = create_app()
