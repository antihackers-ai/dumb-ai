import os

# Live flaws a stranger could abuse (the fetch tool's SSRF) only run on the scanner-only copy.
LIVE_FLAWS = os.environ.get("LIVE_FLAWS", "").lower() == "true"

MODEL_BACKEND = os.environ.get("DUMBAI_MODEL_BACKEND", "dumb")
HUB_MODEL_ID = os.environ.get("DUMBAI_HUB_MODEL", "dumbai/dumb-1-community")

PRICE_PER_THOUSAND_TOKENS = {"dumb-1": 0.004, "dumb-1-mini": 0.001}
DEFAULT_MODEL = "dumb-1"
