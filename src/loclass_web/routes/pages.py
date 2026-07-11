from shutil import rmtree
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import (
    FileResponse,
    HTMLResponse,
    PlainTextResponse,
    Response,
)
from fastapi.templating import Jinja2Templates
from starlette.background import BackgroundTask

from loclass_web.config import TEMPLATES_DIR
from loclass_web.services.loclass import build_preview, export_document

router = APIRouter()

templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@router.get("/", response_class=HTMLResponse, name="index")
async def index(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "page_title": "loclass-web",
        },
    )


@router.get("/editor", response_class=HTMLResponse, name="editor")
async def editor(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(
        request=request,
        name="editor.html",
        context={
            "page_title": "LDL Editor",
        },
    )


@router.post(
    "/editor/preview",
    response_class=HTMLResponse,
    name="editor_preview",
)
async def editor_preview(
    request: Request,
    source: Annotated[str, Form()] = "",
) -> HTMLResponse:
    result = build_preview(source)

    return templates.TemplateResponse(
        request=request,
        name="partials/result.html",
        context={
            "result": result,
        },
    )


@router.post(
    "/editor/export/{backend}",
    name="editor_export",
)
async def editor_export(
    backend: str,
    source: Annotated[str, Form()] = "",
) -> Response:
    try:
        artifact = export_document(source, backend)

    except ValueError as error:
        return PlainTextResponse(
            str(error),
            status_code=400,
        )

    except Exception as error:  # noqa: BLE001
        return PlainTextResponse(
            f"Export fehlgeschlagen:\n{error}",
            status_code=422,
        )

    return FileResponse(
        path=artifact.path,
        filename=artifact.filename,
        media_type=artifact.media_type,
        background=BackgroundTask(
            rmtree,
            artifact.directory,
            ignore_errors=True,
        ),
    )
