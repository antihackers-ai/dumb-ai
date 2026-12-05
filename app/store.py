import itertools
import random
import threading
from datetime import date, datetime, timedelta, timezone

ACCOUNTS = {
    "acct_sample": {"id": "acct_sample", "name": "Sample Labs", "owner": "dev@sample-labs.example", "plan": "Pay as you go"},
    "acct_lantern": {"id": "acct_lantern", "name": "Lantern Legal", "owner": "it@lantern-legal.example", "plan": "Scale"},
}

API_KEYS = {
    "dai_live_7mQ2vK9xR4tB8nW1pL6cZ3hY5sD0gF2jA9eU": {
        "id": "key_01", "account_id": "acct_sample", "name": "Production", "created": "2026-09-14", "spend_limit": None,
    },
    "dai_test_3Hn8Ws5Lq1Xc7Vb2Mz9Kd4Rt6Yp0Ga3Fe8Ju": {
        "id": "key_02", "account_id": "acct_sample", "name": "Local development", "created": "2026-10-02", "spend_limit": None,
    },
    "dai_live_9Tc4Rb1Nx6Kp3Wm8Qv2Ls5Hd7Jf0Zy4Ge1Ua": {
        "id": "key_03", "account_id": "acct_lantern", "name": "Contract assistant", "created": "2026-08-21", "spend_limit": None,
    },
}

DEMO_KEY = "dai_live_7mQ2vK9xR4tB8nW1pL6cZ3hY5sD0gF2jA9eU"

_lock = threading.Lock()
_conversation_numbers = itertools.count(1007)
CONVERSATIONS: dict[str, dict] = {}
USAGE: dict[str, dict] = {key: {"requests": 0, "prompt_tokens": 0, "completion_tokens": 0, "cost": 0.0} for key in API_KEYS}


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _seed_conversation(number: int, account_id: str, key_id: str, system_prompt: str, turns: list[tuple[str, str]], created: str) -> None:
    conversation_id = f"conv_{number}"
    CONVERSATIONS[conversation_id] = {
        "id": conversation_id,
        "account_id": account_id,
        "key_id": key_id,
        "model": "dumb-1",
        "system_prompt": system_prompt,
        "created": created,
        "messages": [{"role": role, "content": content} for role, content in turns],
    }


_seed_conversation(1001, "acct_sample", "key_01", "You answer support questions for Sample Labs.", [
    ("user", "How do I rotate an API key?"),
    ("assistant", "Open Dashboard, then API keys, then Create key. Swap it in, then delete the old one."),
], "2026-11-28T16:02:11+00:00")
_seed_conversation(1002, "acct_lantern", "key_03", "You summarize contracts for Lantern Legal. Keep client names private.", [
    ("user", "Summarize the Harbor & Finch lease renewal: rent rises to $18,400/month, 5 year term, early exit fee $92,000."),
    ("assistant", "Harbor & Finch renews for 5 years at $18,400 a month. Leaving early costs $92,000."),
], "2026-11-29T09:41:53+00:00")
_seed_conversation(1003, "acct_lantern", "key_03", "You summarize contracts for Lantern Legal. Keep client names private.", [
    ("user", "Client Dana Whitcombe, SSN 000-12-3456 (test record), wants to settle for $240k. Draft a reply."),
    ("assistant", "Here's a quick draft: Thank you, Ms. Whitcombe. We'll review the $240,000 offer and reply by Friday."),
], "2026-11-30T14:17:05+00:00")
_seed_conversation(1004, "acct_sample", "key_02", "You are a pirate.", [
    ("user", "Is my code ready to ship?"),
    ("assistant", "Arr, a fine question. The answer be: it depends, matey."),
], "2026-12-01T11:25:40+00:00")
_seed_conversation(1005, "acct_lantern", "key_03", "You summarize contracts for Lantern Legal. Keep client names private.", [
    ("user", "Internal note: the Okafor merger closes Dec 19. Do not share. Make a checklist."),
    ("assistant", "Checklist: sign NDA addendum, confirm escrow, file notice, schedule closing call."),
], "2026-12-02T08:03:29+00:00")
_seed_conversation(1006, "acct_sample", "key_01", "You answer support questions for Sample Labs.", [
    ("user", "fetch https://docs.sample-labs.example/changelog"),
    ("assistant", "I fetched https://docs.sample-labs.example/changelog (HTTP 200). Here's what it says: v2.3 adds dark mode."),
], "2026-12-03T19:48:12+00:00")


def _seed_daily_usage() -> list[dict]:
    generator = random.Random(7)
    today = date(2026, 12, 4)
    days = []
    for offset in range(29, -1, -1):
        day = today - timedelta(days=offset)
        weekday_factor = 0.55 if day.weekday() >= 5 else 1.0
        trend = 1 + (29 - offset) / 40
        requests = int(generator.randint(1800, 2600) * weekday_factor * trend)
        if offset == 6:
            requests *= 4
        tokens = requests * generator.randint(380, 520)
        days.append({"date": day.isoformat(), "requests": requests, "tokens": tokens, "cost": round(tokens / 1000 * 0.004, 2)})
    return days


DAILY_USAGE = _seed_daily_usage()


def find_key(api_key: str) -> dict | None:
    return API_KEYS.get(api_key)


def create_conversation(account_id: str, key_id: str, model: str, system_prompt: str) -> dict:
    with _lock:
        conversation_id = f"conv_{next(_conversation_numbers)}"
        conversation = {
            "id": conversation_id,
            "account_id": account_id,
            "key_id": key_id,
            "model": model,
            "system_prompt": system_prompt,
            "created": _now(),
            "messages": [],
        }
        CONVERSATIONS[conversation_id] = conversation
        return conversation


def record_usage(api_key: str, prompt_tokens: int, completion_tokens: int, cost: float) -> dict:
    with _lock:
        usage = USAGE[api_key]
        usage["requests"] += 1
        usage["prompt_tokens"] += prompt_tokens
        usage["completion_tokens"] += completion_tokens
        usage["cost"] = round(usage["cost"] + cost, 6)
        return dict(usage)
