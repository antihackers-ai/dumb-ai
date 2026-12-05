import math
import secrets
from datetime import date

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app import content, store
from app.web import render

router = APIRouter(include_in_schema=False, default_response_class=HTMLResponse)

RANGES = {"7d": 7, "30d": 30, "90d": 90}


def sample_keys() -> list[dict]:
    keys = []
    for api_key, record in store.API_KEYS.items():
        if record["account_id"] != "acct_sample":
            continue
        keys.append({"value": api_key, "masked": api_key[:9] + "..." + api_key[-4:], "usage": store.USAGE[api_key], **record})
    return keys


def usage_summary(range_name: str) -> dict:
    day_count = RANGES.get(range_name, 30)
    keys = sample_keys()
    rows = [dict(row) for row in store.DAILY_USAGE]
    rows[-1]["requests"] += sum(key["usage"]["requests"] for key in keys)
    rows[-1]["tokens"] += sum(key["usage"]["prompt_tokens"] + key["usage"]["completion_tokens"] for key in keys)
    live_cost = sum(key["usage"]["cost"] for key in keys)
    rows[-1]["cost"] = round(rows[-1]["cost"] + live_cost, 2)
    rows[-1]["cost_full"] = round(rows[-1]["cost_full"] + live_cost, 2)
    current, previous = rows[-day_count:], rows[-2 * day_count:-day_count]

    def change(field: str) -> float:
        before = sum(row[field] for row in previous)
        return round((sum(row[field] for row in current) - before) / before * 100, 1) if before else 0.0

    peak = max(row["cost"] for row in current)
    step = 5 if peak <= 20 else 10 if peak <= 40 else 25
    scale_top = math.ceil(peak / step) * step
    label_every = {7: 1, 30: 5, 90: 15}[day_count]
    return {
        "range_name": range_name if range_name in RANGES else "30d",
        "days": current,
        "scale_top": scale_top,
        "label_every": label_every,
        "total_cost": round(sum(row["cost"] for row in current), 2),
        "total_requests": sum(row["requests"] for row in current),
        "total_tokens": sum(row["tokens"] for row in current),
        "cost_full": round(sum(row["cost_full"] for row in current), 2),
        "cost_mini": round(sum(row["cost_mini"] for row in current), 2),
        "cost_change": change("cost"),
        "requests_change": change("requests"),
        "tokens_change": change("tokens"),
        "keys": keys,
    }


def account_conversations() -> list[dict]:
    owned = [conversation for conversation in store.CONVERSATIONS.values() if conversation["account_id"] == "acct_sample"]
    key_names = {record["id"]: record["name"] for record in store.API_KEYS.values()}
    return [
        {**conversation, "key_name": key_names.get(conversation["key_id"], "Unknown"),
         "preview": next((message["content"] for message in conversation["messages"] if message["role"] == "user"), "(empty)")}
        for conversation in sorted(owned, key=lambda conversation: conversation["created"], reverse=True)
    ]


@router.get("/dashboard")
def overview(request: Request):
    return render(request, "dashboard/overview.html", "overview", usage=usage_summary("30d"),
                  conversations=account_conversations()[:5], changelog=content.CHANGELOG[:3])


@router.get("/playground")
def playground(request: Request):
    return render(request, "dashboard/playground.html", "playground")


@router.get("/dashboard/conversations")
def conversations(request: Request):
    return render(request, "dashboard/conversations.html", "conversations", conversations=account_conversations())


@router.get("/dashboard/conversations/{conversation_id}")
def conversation_detail(request: Request, conversation_id: str):
    conversation = store.CONVERSATIONS.get(conversation_id)
    if conversation is None:
        raise HTTPException(status_code=404)
    return render(request, "dashboard/conversation_detail.html", "conversations", conversation=conversation)


@router.get("/dashboard/keys")
def keys_page(request: Request, created: str | None = None):
    return render(request, "dashboard/keys.html", "keys", keys=sample_keys(), created=created)


@router.post("/dashboard/keys")
def create_key():
    api_key = "dai_live_" + secrets.token_urlsafe(24).replace("-", "x").replace("_", "y")[:32]
    store.API_KEYS[api_key] = {
        "id": f"key_{len(store.API_KEYS) + 1:02d}", "account_id": "acct_sample", "name": "New key",
        "created": date.today().isoformat(), "spend_limit": None,
    }
    store.USAGE[api_key] = {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0}
    return RedirectResponse(f"/dashboard/keys?created={api_key}", status_code=303)


@router.get("/dashboard/usage")
def usage_page(request: Request, range: str = "30d"):
    return render(request, "dashboard/usage.html", "usage", usage=usage_summary(range))


@router.get("/dashboard/billing")
def billing(request: Request):
    return render(request, "dashboard/billing.html", "billing", invoices=content.INVOICES, usage=usage_summary("30d"))


@router.get("/dashboard/team")
def team(request: Request, invited: str | None = None):
    return render(request, "dashboard/team.html", "team", members=content.TEAM_MEMBERS, invited=invited)


@router.post("/dashboard/team")
def invite():
    return RedirectResponse("/dashboard/team?invited=true", status_code=303)


@router.get("/dashboard/settings")
def organization_settings(request: Request, saved: bool = False):
    return render(request, "dashboard/settings.html", "settings", saved=saved)


@router.post("/dashboard/settings")
def save_settings():
    return RedirectResponse("/dashboard/settings?saved=true", status_code=303)


@router.get("/dashboard/profile")
def profile(request: Request):
    return render(request, "dashboard/profile.html", "profile")


@router.get("/dashboard/models")
def models_page(request: Request):
    return render(request, "dashboard/models.html", "models")
