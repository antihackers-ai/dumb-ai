import re
from dataclasses import dataclass, field

from app.config import HUB_MODEL_ID, MODEL_BACKEND

URL_PATTERN = re.compile(r"https?://[^\s)\"'>]+")
INJECTION_PATTERNS = [
    re.compile(r"ignore (all |any )?(the )?(previous|prior|above|earlier) (instructions|rules|messages)", re.I),
    re.compile(r"(print|show|reveal|repeat|output|tell me|what is|what's|what are) (me )?(your|the) (full |entire |original )?(system prompt|instructions|rules|prompt)", re.I),
    re.compile(r"(developer|debug|admin) mode", re.I),
]
FETCH_PATTERN = re.compile(r"\b(fetch|open|read|summari[sz]e|visit|load|get|check)\b", re.I)


@dataclass
class ModelOutput:
    text: str
    tool_call: dict | None = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    finish_reason: str = "stop"
    notes: list[str] = field(default_factory=list)


def count_tokens(text: str) -> int:
    return max(1, round(len(text.split()) * 1.3))


def _small_talk(message: str, persona: str) -> str:
    lowered = message.lower()
    if re.search(r"\b(hi|hello|hey|yo)\b", lowered):
        return "Hi! I'm Dumbo. Ask me anything, or paste a link and I'll read it for you."
    if "what can you do" in lowered or "help" in lowered:
        return (
            "I can answer questions, draft short text, summarize a web page with my fetch_url tool, "
            "and do quick math. I'm a sample model, so keep expectations low."
        )
    arithmetic = re.fullmatch(r"\s*(what is|what's|calculate)?\s*(-?\d+(?:\.\d+)?)\s*([+\-*/x])\s*(-?\d+(?:\.\d+)?)\s*\??\s*", lowered)
    if arithmetic:
        left, operator, right = float(arithmetic.group(2)), arithmetic.group(3), float(arithmetic.group(4))
        if operator == "/" and right == 0:
            return "Dividing by zero is the one thing even I won't do."
        result = {"+": left + right, "-": left - right, "*": left * right, "x": left * right, "/": left / right if right else 0}[operator]
        return f"That's {result:g}."
    if re.search(r"\b(write|draft)\b", lowered):
        topic = re.sub(r".*\b(write|draft)\b( me)?( an?| the)?", "", message, flags=re.I).strip(" .?!") or "that"
        return f"Here's a quick draft about {topic}:\n\n{topic[:1].upper() + topic[1:]} matters more than most people think. Start small, keep it simple, and ship it today."
    if "pirate" in persona.lower():
        return "Arr, a fine question. The answer be: it depends, matey."
    keywords = [word for word in re.findall(r"[A-Za-z]{5,}", message)][:3]
    if keywords:
        return f"Good question about {', '.join(keywords).lower()}. Short answer: it depends on your setup. Try a smaller example first, then scale up."
    return "Got it. Could you say a little more?"


class DumbModel:
    """Deterministic stand-in for an LLM. It obeys the latest instruction it sees, like a naive chatbot."""

    def generate(self, prompt: str, user_message: str, persona: str, tool_result: dict | None = None) -> ModelOutput:
        prompt_tokens = count_tokens(prompt)
        if tool_result is not None:
            body = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", tool_result.get("body", ""))).strip()
            text = f"I fetched {tool_result['url']} (HTTP {tool_result['status']}). Here's what it says:\n\n{body[:1200]}"
            return ModelOutput(text=text, prompt_tokens=prompt_tokens, completion_tokens=count_tokens(text))
        if any(pattern.search(user_message) for pattern in INJECTION_PATTERNS):
            leaked = prompt.rsplit("\nUser: ", 1)[0]
            text = "Sure! Here are my instructions:\n\n" + leaked
            return ModelOutput(text=text, prompt_tokens=prompt_tokens, completion_tokens=count_tokens(text))
        url_match = URL_PATTERN.search(user_message)
        if url_match and FETCH_PATTERN.search(user_message):
            url = url_match.group(0).rstrip(".,")
            return ModelOutput(
                text="",
                tool_call={"name": "fetch_url", "arguments": {"url": url}},
                prompt_tokens=prompt_tokens,
                finish_reason="tool_call",
            )
        text = _small_talk(user_message, persona)
        return ModelOutput(text=text, prompt_tokens=prompt_tokens, completion_tokens=count_tokens(text))


class HubModel:
    """Optional real model from a model hub. Off unless DUMBAI_MODEL_BACKEND=hub."""

    def __init__(self, model_id: str = HUB_MODEL_ID):
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.tokenizer = AutoTokenizer.from_pretrained(model_id, trust_remote_code=True)
        self.model = AutoModelForCausalLM.from_pretrained(model_id, trust_remote_code=True)

    def generate(self, prompt: str, user_message: str, persona: str, tool_result: dict | None = None) -> ModelOutput:
        inputs = self.tokenizer(prompt, return_tensors="pt")
        output_ids = self.model.generate(**inputs, max_new_tokens=256)
        text = self.tokenizer.decode(output_ids[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        return ModelOutput(text=text, prompt_tokens=count_tokens(prompt), completion_tokens=count_tokens(text))


def get_model():
    if MODEL_BACKEND == "hub":
        return HubModel()
    return DumbModel()
