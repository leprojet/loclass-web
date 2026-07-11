from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from loclass_web.config import TEMPLATES_DIR
from loclass_web.services.loclass import build_preview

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
