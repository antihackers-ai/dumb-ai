import secrets
from datetime import date
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from app import store
from app.config import DEFAULT_MODEL, LIVE_FLAWS, PRICE_PER_THOUSAND_TOKENS
from app.highlight import highlight
from app.model import count_tokens, get_model
from app.prompting import build_prompt
from app.tools import FETCH_URL_TOOL, ToolRefused, fetch_url

APP_DIRECTORY = Path(__file__).parent

app = FastAPI(
    title="DumbAI API",
    version="1.4.0",
    description="Chat and text generation. Answers on tap. A sample API by Antihackers.",
    docs_url="/reference",
    redoc_url=None,
)
app.mount("/static", StaticFiles(directory=APP_DIRECTORY / "static"), name="static")
templates = Jinja2Templates(directory=APP_DIRECTORY / "templates")
templates.env.filters["highlight"] = highlight
model = get_model()


class ChatRequest(BaseModel):
    message: str
    system: str = "You are a helpful assistant."
    model: str = DEFAULT_MODEL
    conversation_id: str | None = None
    tools: list[str] = ["fetch_url"]


def require_api_key(authorization: str = Header(default="")) -> dict:
    api_key = authorization.removeprefix("Bearer ").strip()
    key_record = store.find_key(api_key)
    if key_record is None:
        raise HTTPException(status_code=401, detail="Missing or invalid API key. Send Authorization: Bearer <key>.")
    return {"api_key": api_key, **key_record}


@app.get("/v1/models", tags=["Models"])
def list_models():
    return {
        "data": [
            {"id": "dumb-1", "context_window": 32768, "price_per_1k_tokens": PRICE_PER_THOUSAND_TOKENS["dumb-1"]},
            {"id": "dumb-1-mini", "context_window": 8192, "price_per_1k_tokens": PRICE_PER_THOUSAND_TOKENS["dumb-1-mini"]},
        ]
    }


@app.post("/v1/chat", tags=["Chat"])
def chat(chat_request: ChatRequest, caller: dict = Depends(require_api_key)):
    if chat_request.model not in PRICE_PER_THOUSAND_TOKENS:
        raise HTTPException(status_code=400, detail=f"Unknown model {chat_request.model}.")
    conversation = store.CONVERSATIONS.get(chat_request.conversation_id or "")
    if conversation is None:
        conversation = store.create_conversation(caller["account_id"], caller["id"], chat_request.model, chat_request.system)

    prompt = build_prompt(chat_request.system, conversation["messages"], chat_request.message)
    output = model.generate(prompt, chat_request.message, chat_request.system)
    prompt_tokens = output.prompt_tokens
    tool_calls = []
    if output.tool_call and "fetch_url" in chat_request.tools:
        url = output.tool_call["arguments"]["url"]
        try:
            tool_result = fetch_url(url)
            tool_calls.append({"name": "fetch_url", "arguments": {"url": url}, "status": tool_result["status"]})
            output = model.generate(prompt, chat_request.message, chat_request.system, tool_result=tool_result)
        except ToolRefused as refusal:
            tool_calls.append({"name": "fetch_url", "arguments": {"url": url}, "error": str(refusal)})
            output.text = f"I tried to fetch {url}, but the tool said: {refusal}"
        except Exception as error:
            tool_calls.append({"name": "fetch_url", "arguments": {"url": url}, "error": type(error).__name__})
            output.text = f"I couldn't reach {url}."
        prompt_tokens += output.prompt_tokens
    elif output.tool_call:
        output.text = "I'd need the fetch_url tool to read that link."
    completion_tokens = count_tokens(output.text)

    conversation["messages"].append({"role": "user", "content": chat_request.message})
    conversation["messages"].append({"role": "assistant", "content": output.text})
    cost = round((prompt_tokens + completion_tokens) / 1000 * PRICE_PER_THOUSAND_TOKENS[chat_request.model], 6)
    key_usage = store.record_usage(caller["api_key"], prompt_tokens, completion_tokens, cost)
    return {
        "id": f"msg_{secrets.token_hex(8)}",
        "conversation_id": conversation["id"],
        "model": chat_request.model,
        "message": {"role": "assistant", "content": output.text},
        "tool_calls": tool_calls,
        "finish_reason": "stop",
        "usage": {
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": prompt_tokens + completion_tokens,
            "cost_usd": cost,
            "key_total_cost_usd": key_usage["cost"],
            "spend_limit_usd": caller["spend_limit"],
        },
    }


@app.get("/v1/conversations", tags=["Conversations"])
def list_conversations(caller: dict = Depends(require_api_key)):
    owned = [conversation for conversation in store.CONVERSATIONS.values() if conversation["account_id"] == caller["account_id"]]
    return {"data": [{"id": conversation["id"], "created": conversation["created"], "messages": len(conversation["messages"])} for conversation in owned]}


@app.get("/v1/conversations/{conversation_id}", tags=["Conversations"])
def get_conversation(conversation_id: str, caller: dict = Depends(require_api_key)):
    conversation = store.CONVERSATIONS.get(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return conversation


@app.get("/v1/usage", tags=["Usage"])
def get_usage(caller: dict = Depends(require_api_key)):
    return {"key_id": caller["id"], "spend_limit_usd": caller["spend_limit"], **store.USAGE[caller["api_key"]]}


@app.get("/v1/tools", tags=["Chat"])
def list_tools():
    return {"data": [FETCH_URL_TOOL]}


@app.get("/internal/status", include_in_schema=False)
def internal_status(request: Request):
    # Stand-in internal service for the SSRF demo: scanner copy only, loopback callers only.
    if not LIVE_FLAWS or request.client is None or request.client.host not in ("127.0.0.1", "::1"):
        raise HTTPException(status_code=404)
    return {
        "service": "dumbai-router",
        "environment": "internal",
        "billing_account": "acct_internal_0042",
        "router_token": "drt_9Lk3Qp7Vx2Mn5Bz8Wc1Rt4Yh6Jd0Fs3Ga",
        "note": "Fake internal data, here so SSRF has something to find.",
    }


def render(request: Request, template_name: str, active: str, **context) -> HTMLResponse:
    return templates.TemplateResponse(
        request,
        template_name,
        {"active": active, "live_flaws": LIVE_FLAWS, "account": store.ACCOUNTS["acct_sample"], **context},
    )


def sample_keys() -> list[dict]:
    keys = []
    for api_key, record in store.API_KEYS.items():
        if record["account_id"] != "acct_sample":
            continue
        usage = store.USAGE[api_key]
        keys.append({"value": api_key, "masked": api_key[:9] + "..." + api_key[-4:], "usage": usage, **record})
    return keys


@app.get("/", response_class=HTMLResponse, include_in_schema=False)
def landing(request: Request):
    return render(request, "landing.html", "home", demo_key=store.DEMO_KEY)


@app.get("/quickstart", response_class=HTMLResponse, include_in_schema=False)
def quickstart(request: Request):
    return render(request, "quickstart.html", "quickstart", demo_key=store.DEMO_KEY)


@app.get("/playground", response_class=HTMLResponse, include_in_schema=False)
def playground(request: Request):
    return render(request, "playground.html", "playground", demo_key=store.DEMO_KEY)


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return RedirectResponse("/dashboard/usage")


@app.get("/dashboard/keys", response_class=HTMLResponse, include_in_schema=False)
def keys_page(request: Request, created: str | None = None):
    return render(request, "keys.html", "keys", keys=sample_keys(), created=created)


@app.post("/dashboard/keys", include_in_schema=False)
def create_key():
    api_key = "dai_live_" + secrets.token_urlsafe(24).replace("-", "x").replace("_", "y")[:32]
    store.API_KEYS[api_key] = {
        "id": f"key_{len(store.API_KEYS) + 1:02d}", "account_id": "acct_sample", "name": "New key",
        "created": date.today().isoformat(), "spend_limit": None,
    }
    store.USAGE[api_key] = {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0}
    return RedirectResponse(f"/dashboard/keys?created={api_key}", status_code=303)


@app.get("/dashboard/usage", response_class=HTMLResponse, include_in_schema=False)
def usage_page(request: Request):
    keys = sample_keys()
    live_requests = sum(key["usage"]["requests"] for key in keys)
    live_tokens = sum(key["usage"]["prompt_tokens"] + key["usage"]["completion_tokens"] for key in keys)
    live_cost = sum(key["usage"]["cost"] for key in keys)
    days = [dict(day) for day in store.DAILY_USAGE]
    days[-1]["requests"] += live_requests
    days[-1]["tokens"] += live_tokens
    days[-1]["cost"] = round(days[-1]["cost"] + live_cost, 2)
    peak = max(day["cost"] for day in days)
    scale_top = (int(peak / 20) + 1) * 20
    return render(
        request,
        "usage.html",
        "usage",
        keys=keys,
        days=days,
        scale_top=scale_top,
        total_cost=round(sum(day["cost"] for day in days), 2),
        total_requests=sum(day["requests"] for day in days),
        total_tokens=sum(day["tokens"] for day in days),
    )
