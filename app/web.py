from pathlib import Path

from fastapi import Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app import content, store
from app.config import LIVE_FLAWS
from app.highlight import highlight

templates = Jinja2Templates(directory=Path(__file__).parent / "templates")
templates.env.filters["highlight"] = highlight
templates.env.globals.update(
    mega_menu=content.MEGA_MENU,
    footer_columns=content.FOOTER_COLUMNS,
    docs_nav=content.DOCS_NAV,
    models=content.MODELS,
    demo_key=store.DEMO_KEY,
    live_flaws=LIVE_FLAWS,
)


def render(request: Request, template_name: str, active: str = "", status_code: int = 200, **context) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        template_name,
        {"active": active, "account": store.ACCOUNTS["acct_sample"], **context},
        status_code=status_code,
    )
