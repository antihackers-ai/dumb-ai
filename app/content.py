import random
from datetime import date, timedelta

MODELS = [
    {
        "id": "dumb-1",
        "badge": "Flagship",
        "tagline": "Our most capable model for chat, writing and tool use.",
        "description": "dumb-1 handles long conversations, follows instructions closely and calls tools when a link or a lookup would help. It's the default for new keys.",
        "context": 32768,
        "max_output": 4096,
        "price": 0.004,
        "speed": "184 ms",
        "throughput": "92 tokens/s",
        "released": "2026-09-30",
        "status": "Generally available",
        "tools": True,
        "strengths": ["Multi-turn chat", "Drafting and rewriting", "Tool calls with fetch_url", "Structured JSON output"],
        "scores": [("DumbBench reasoning", 71), ("Instruction following", 83), ("Tool selection", 78), ("Summaries", 80)],
        "example_prompt": "Summarize this week's support tickets in three bullets.",
        "example_answer": "Most tickets were about key rotation. Two customers hit 401s after a deploy. One asked for invoices in CSV.",
    },
    {
        "id": "dumb-1-mini",
        "badge": "Fast",
        "tagline": "Small, quick and cheap for high-volume work.",
        "description": "dumb-1-mini is built for autocomplete, tagging, routing and short replies where speed and price matter more than depth.",
        "context": 8192,
        "max_output": 1024,
        "price": 0.001,
        "speed": "61 ms",
        "throughput": "240 tokens/s",
        "released": "2026-10-14",
        "status": "Generally available",
        "tools": True,
        "strengths": ["Classification and tagging", "Short replies", "Routing", "Autocomplete"],
        "scores": [("DumbBench reasoning", 52), ("Instruction following", 74), ("Tool selection", 61), ("Summaries", 66)],
        "example_prompt": "Tag this message: 'my invoice is wrong'",
        "example_answer": "billing, invoice, needs-human",
    },
    {
        "id": "dumb-1-long",
        "badge": "Preview",
        "tagline": "128K context for contracts, transcripts and codebases.",
        "description": "dumb-1-long reads whole documents in one request. Use it when the answer depends on page 80 of a 120-page PDF.",
        "context": 131072,
        "max_output": 8192,
        "price": 0.008,
        "speed": "410 ms",
        "throughput": "55 tokens/s",
        "released": "2026-11-20",
        "status": "Preview",
        "tools": True,
        "strengths": ["Long documents", "Contract review", "Meeting transcripts", "Cross-reference questions"],
        "scores": [("DumbBench reasoning", 69), ("Instruction following", 80), ("Tool selection", 72), ("Long-context recall", 88)],
        "example_prompt": "Which clause in this lease covers early exit?",
        "example_answer": "Clause 14.2 on page 31. Leaving early costs six months of rent.",
    },
    {
        "id": "dumb-0",
        "badge": "Legacy",
        "tagline": "Our first model. Retires March 31, 2027.",
        "description": "dumb-0 stays available for existing integrations. Move to dumb-1-mini for the same price class and better answers.",
        "context": 4096,
        "max_output": 512,
        "price": 0.002,
        "speed": "140 ms",
        "throughput": "110 tokens/s",
        "released": "2025-06-02",
        "status": "Deprecated",
        "tools": False,
        "strengths": ["Existing integrations"],
        "scores": [("DumbBench reasoning", 38), ("Instruction following", 55), ("Tool selection", 0), ("Summaries", 49)],
        "example_prompt": "Say hello",
        "example_answer": "Hello.",
    },
]
MODELS_BY_ID = {model["id"]: model for model in MODELS}

MEGA_MENU = [
    {
        "title": "Product",
        "links": [
            ("/models", "Models", "Four sizes, one API"),
            ("/playground", "Playground", "Try prompts in the browser"),
            ("/pricing", "Pricing", "Pay per token, no seats"),
            ("/changelog", "Changelog", "What shipped this week"),
            ("/status", "Status", "Uptime and incidents"),
        ],
        "feature": ("/models/dumb-1-long", "New: dumb-1-long", "128K context in preview", "models-hero"),
    },
    {
        "title": "Developers",
        "links": [
            ("/docs", "Documentation", "Guides and concepts"),
            ("/docs/quickstart", "Quickstart", "First answer in a minute"),
            ("/reference", "API reference", "Every endpoint and field"),
            ("/docs/sdks", "SDKs", "Python and JavaScript"),
            ("/docs/webhooks", "Webhooks", "Usage and spend events"),
        ],
        "feature": ("/blog/tool-calling-in-production", "Tool calling in production", "Read the guide", "blog-tool-calling"),
    },
    {
        "title": "Customers",
        "links": [
            ("/customers", "All stories", "Teams that ship with DumbAI"),
            ("/customers/lantern-legal", "Lantern Legal", "Contract summaries"),
            ("/customers/brightloaf", "Brightloaf Bakery Co.", "Order inbox on autopilot"),
            ("/customers/parcelpine", "Parcelpine", "Shipping support at scale"),
        ],
        "feature": ("/customers/mossgrove-schools", "Mossgrove Schools", "Lesson help for 40 schools", "customer-mossgrove"),
    },
    {
        "title": "Company",
        "links": [
            ("/about", "About", "Who we are"),
            ("/careers", "Careers", "Eight open roles"),
            ("/blog", "Blog", "Notes from the team"),
            ("/contact", "Contact sales", "Volume pricing and terms"),
        ],
        "feature": ("/careers", "We're hiring", "Remote-friendly, eight roles", "careers-hero"),
    },
]

FOOTER_COLUMNS = [
    ("Product", [("/models", "Models"), ("/pricing", "Pricing"), ("/playground", "Playground"), ("/changelog", "Changelog"), ("/status", "Status")]),
    ("Models", [("/models/dumb-1", "dumb-1"), ("/models/dumb-1-mini", "dumb-1-mini"), ("/models/dumb-1-long", "dumb-1-long"), ("/models/dumb-0", "dumb-0 (legacy)")]),
    ("Developers", [("/docs", "Docs"), ("/docs/quickstart", "Quickstart"), ("/reference", "API reference"), ("/openapi.json", "OpenAPI spec"), ("/docs/sdks", "SDKs")]),
    ("Customers", [("/customers", "Stories"), ("/customers/lantern-legal", "Legal"), ("/customers/brightloaf", "Retail"), ("/customers/mossgrove-schools", "Education")]),
    ("Company", [("/about", "About"), ("/careers", "Careers"), ("/blog", "Blog"), ("/contact", "Contact")]),
]

CUSTOMERS = [
    {
        "slug": "lantern-legal", "name": "Lantern Legal", "industry": "Legal", "photo": "customer-lantern", "size": "220 people",
        "headline": "Lantern Legal reads 3,000 contracts a month without adding headcount",
        "quote": "Our associates stopped skimming leases at midnight. dumb-1-long reads the whole thing and points at the clause.",
        "person": "Maya Okonkwo", "role": "Head of Legal Operations",
        "metrics": [("3,000", "contracts summarized a month"), ("71%", "less time on first review"), ("4 weeks", "from pilot to production")],
        "challenge": "Lantern's associates spent their first two years reading leases line by line to find exit fees, renewal terms and indemnities. Review queues ran a week behind.",
        "solution": "The firm sends every new contract to dumb-1-long with a short system prompt per contract type. Summaries land in their matter system with clause references attached.",
        "results": "First-pass review dropped from 90 minutes to 26. Partners now read the summary first and the contract second.",
    },
    {
        "slug": "brightloaf", "name": "Brightloaf Bakery Co.", "industry": "Retail", "photo": "customer-brightloaf", "size": "14 bakeries",
        "headline": "Brightloaf answers every order question before the ovens are hot",
        "quote": "Half our email used to be 'is the sourdough gluten free'. Now the inbox mostly answers itself.",
        "person": "Tomás Ferreira", "role": "Co-founder",
        "metrics": [("64%", "of emails answered automatically"), ("2 min", "median first reply"), ("$41", "monthly API spend")],
        "challenge": "Fourteen bakeries, one shared inbox and a team that starts work at 4 a.m. Simple questions waited until lunch.",
        "solution": "A small script sends each new email to dumb-1-mini to tag it, then to dumb-1 with the menu and opening hours for a draft reply.",
        "results": "Most questions are answered in minutes. Staff review drafts for custom cake orders only.",
    },
    {
        "slug": "mossgrove-schools", "name": "Mossgrove Schools", "industry": "Education", "photo": "customer-mossgrove", "size": "40 schools",
        "headline": "Mossgrove gives 18,000 students a patient homework helper",
        "quote": "Teachers wanted a helper that explains instead of answering. A careful system prompt got us there.",
        "person": "Grace Lindqvist", "role": "Director of Digital Learning",
        "metrics": [("18,000", "students"), ("40", "schools"), ("92%", "teacher approval in pilot")],
        "challenge": "After-hours homework help was uneven across the district. Families without tutors fell behind.",
        "solution": "Mossgrove built a study helper on dumb-1 with a system prompt per subject and grade. Conversations are kept so teachers can review them.",
        "results": "Students use it most between 7 and 9 p.m. Teachers say questions in class got sharper.",
    },
    {
        "slug": "kitewell-travel", "name": "Kitewell Travel", "industry": "Travel", "photo": "customer-kitewell", "size": "85 people",
        "headline": "Kitewell turns a 30-email itinerary into one clear plan",
        "quote": "Our planners paste the whole thread and get a day-by-day plan back. Clients notice.",
        "person": "Daniel Asante", "role": "VP Operations",
        "metrics": [("30 → 1", "emails to itinerary"), ("3x", "more trips per planner"), ("4.9", "client rating")],
        "challenge": "Custom trips are planned over long email threads. Turning them into a clean itinerary took a planner an afternoon.",
        "solution": "Planners send the thread to dumb-1-long, which returns a structured itinerary as JSON for their booking tool.",
        "results": "Itineraries take ten minutes to check instead of three hours to write.",
    },
    {
        "slug": "parcelpine", "name": "Parcelpine", "industry": "Logistics", "photo": "customer-parcelpine", "size": "1,200 people",
        "headline": "Parcelpine handles 40,000 'where is my parcel' chats a day",
        "quote": "The fetch tool reads our tracking page, so answers are always current. No integration project needed.",
        "person": "Ines Moreau", "role": "Head of Customer Experience",
        "metrics": [("40K", "chats a day"), ("83%", "resolved without an agent"), ("180 ms", "median first token")],
        "challenge": "Peak season tripled chat volume. Hiring and training agents for eight weeks a year didn't work.",
        "solution": "Their chat widget calls dumb-1 with fetch_url enabled. The model reads the public tracking page for the parcel and answers.",
        "results": "Agents now handle damaged parcels and claims. Everything else is answered in seconds.",
    },
    {
        "slug": "tidewater-clinics", "name": "Tidewater Clinics", "industry": "Healthcare", "photo": "customer-tidewater", "size": "9 clinics",
        "headline": "Tidewater's front desk spends less time on the phone",
        "quote": "Booking questions, parking, opening hours. The assistant handles the routine so our staff can look up.",
        "person": "Dr. Aaron Whitfield", "role": "Medical Director",
        "metrics": [("52%", "fewer routine calls"), ("9", "clinics live"), ("24/7", "answers for patients")],
        "challenge": "Reception teams spent most of the morning answering the same booking and directions questions.",
        "solution": "A web chat on dumb-1-mini answers routine questions and hands anything clinical to staff.",
        "results": "Phones are quieter and patients get answers at 10 p.m.",
    },
]
CUSTOMERS_BY_SLUG = {customer["slug"]: customer for customer in CUSTOMERS}

LOGO_WALL = ["Lantern Legal", "Brightloaf", "Mossgrove", "Kitewell", "Parcelpine", "Tidewater", "Quillstack", "Fernhouse"]

USE_CASES = [
    ("usecase-support", "Support", "Answer the easy tickets", "Draft replies from your help center and hand off the rest."),
    ("usecase-legal", "Legal", "Read the whole contract", "Summaries with clause references, in seconds."),
    ("usecase-commerce", "Commerce", "Run a shop inbox", "Order questions, returns and stock checks."),
    ("usecase-education", "Education", "Patient homework help", "Explain, don't just answer, with a system prompt per class."),
    ("usecase-research", "Research", "Make sense of piles", "Pull themes from notes, surveys and transcripts."),
    ("usecase-engineering", "Engineering", "Internal tools", "Changelogs, runbooks and on-call summaries."),
]

POSTS = [
    {
        "slug": "tool-calling-in-production", "title": "Tool calling in production: what we learned from 2 billion calls",
        "tag": "Engineering", "date": "2026-11-26", "author": "Rafael Souza", "role": "Staff Engineer", "cover": "blog-tool-calling", "minutes": 9,
        "excerpt": "Letting a model fetch a page sounds simple. Timeouts, redirects and giant pages make it interesting.",
        "body": [
            ("Why fetch_url", "Most questions our customers' users ask depend on something the model hasn't seen: a tracking page, a changelog, a menu. Giving dumb-1 a single, boring tool that downloads a page covered more ground than any clever integration."),
            ("Keep the tool small", "fetch_url takes one argument. The model picks the URL; we download it, strip the markup and hand back the first few thousand characters. Smaller tools are easier for the model to use correctly."),
            ("Timeouts are a product decision", "We cap each fetch at five seconds. Users would rather get 'that page is slow' than wait twenty seconds for a perfect answer."),
            ("What's next", "We're working on letting you register your own tools with a JSON schema. Tell us what you'd build in the forum."),
        ],
        "code": 'curl "http://localhost:8084/v1/chat" \\\n  -H "Authorization: Bearer $DUMBAI_KEY" \\\n  -d \'{"message": "Summarize https://example.com", "tools": ["fetch_url"]}\'',
    },
    {
        "slug": "understanding-your-bill", "title": "Understanding your bill: tokens, keys and the usage page",
        "tag": "Product", "date": "2026-11-12", "author": "Hannah Becker", "role": "Product Manager", "cover": "blog-spend", "minutes": 5,
        "excerpt": "Where every cent goes, how we count tokens, and how to read the new usage charts.",
        "body": [
            ("Tokens in, tokens out", "Every response includes a usage block with prompt tokens, completion tokens and the cost of that request. The dashboard adds them up per key and per day."),
            ("One key per app", "Bills are grouped by key. Give each app or environment its own key and the usage page tells you which one grew."),
            ("New: 7, 30 and 90 day views", "The usage page now switches between ranges and compares each period with the one before."),
        ],
        "code": 'curl "http://localhost:8084/v1/usage" -H "Authorization: Bearer $DUMBAI_KEY"',
    },
    {
        "slug": "faster-first-tokens", "title": "How we cut time to first token by 38%",
        "tag": "Infrastructure", "date": "2026-10-29", "author": "Mei Tanaka", "role": "Infrastructure Lead", "cover": "blog-latency", "minutes": 7,
        "excerpt": "Smarter routing, warmer pools and fewer round trips brought median latency to 184 ms.",
        "body": [
            ("Measure the right thing", "Users feel the first token, not the last. We moved our main latency target from total time to time to first token."),
            ("Warm pools", "Cold starts were a quarter of our slow requests. Keeping a small warm pool per region fixed most of them."),
            ("Fewer hops", "The request path used to cross three services before reaching a model. Now it crosses one."),
        ],
        "code": 'curl -N "http://localhost:8084/v1/chat" \\\n  -H "Authorization: Bearer $DUMBAI_KEY" \\\n  -d \'{"message": "Hello", "stream": true}\'',
    },
]
POSTS_BY_SLUG = {post["slug"]: post for post in POSTS}

CHANGELOG = [
    ("2026-12-02", "Dashboard", "Usage ranges and comparisons", "The usage page switches between 7, 30 and 90 days and compares each period with the one before it."),
    ("2026-11-20", "Models", "dumb-1-long in preview", "128K context for long documents. Available to every account at $0.008 per 1K tokens."),
    ("2026-11-14", "API", "Streaming responses", "Set \"stream\": true on /v1/chat to receive server-sent events as the answer is written."),
    ("2026-11-06", "API", "Conversation history endpoint", "GET /v1/conversations/{id} returns the full history of a conversation."),
    ("2026-10-29", "Infrastructure", "38% faster first tokens", "Median time to first token is now 184 ms on dumb-1."),
    ("2026-10-14", "Models", "dumb-1-mini is generally available", "Our small model is out of preview, at $0.001 per 1K tokens."),
    ("2026-10-02", "SDK", "Python SDK 1.4", "Typed responses, retries with backoff and async support."),
    ("2026-09-30", "Models", "dumb-1 with tool calling", "dumb-1 can call fetch_url to read a web page while it answers."),
    ("2026-09-12", "Dashboard", "Team members and roles", "Invite teammates as Owner, Developer or Billing."),
]

STATUS_COMPONENTS = ["Chat API", "Conversations API", "Playground", "Dashboard", "Webhooks", "dumb-1", "dumb-1-mini", "dumb-1-long"]

INCIDENTS = [
    ("2026-11-28", "Elevated latency on dumb-1-long", "Resolved", "Long requests took up to 4x longer for 38 minutes while a node pool was replaced."),
    ("2026-11-09", "Dashboard usage charts delayed", "Resolved", "Usage charts lagged by up to 20 minutes. API traffic was not affected."),
    ("2026-10-21", "Webhook deliveries retried", "Resolved", "About 2% of webhook deliveries were retried after a queue failover."),
]


def uptime_bars(component: str) -> list[str]:
    generator = random.Random(component)
    bars = []
    for _ in range(90):
        roll = generator.random()
        bars.append("down" if roll < 0.006 else "degraded" if roll < 0.03 else "up")
    return bars


JOBS = [
    ("Engineering", "Senior Backend Engineer, API Platform", "Remote (US / EU)"),
    ("Engineering", "Infrastructure Engineer, Inference", "San Francisco or remote"),
    ("Engineering", "Frontend Engineer, Dashboard", "Remote (US)"),
    ("Research", "Research Engineer, Evaluations", "San Francisco"),
    ("Product", "Product Designer", "Remote (US / EU)"),
    ("Go to market", "Developer Advocate", "New York or remote"),
    ("Go to market", "Account Executive, Mid-market", "New York"),
    ("Operations", "Support Engineer", "Remote (EU)"),
]

LEADERS = [
    ("Ada Brennan", "Co-founder & CEO"),
    ("Kofi Mensah", "Co-founder & CTO"),
    ("Lucía Navarro", "VP Engineering"),
    ("Sam Whitaker", "Head of Research"),
]

PRICING_PLANS = [
    {"name": "Pay as you go", "price": "$0", "unit": "/ month", "note": "Plus tokens at list price", "cta": "Get a key", "href": "/signup",
     "features": ["All generally available models", "Up to 10 API keys", "7-day conversation history", "Community support"]},
    {"name": "Scale", "price": "$200", "unit": "/ month", "note": "20% off tokens", "cta": "Start with Scale", "href": "/signup", "featured": True,
     "features": ["Everything in Pay as you go", "Unlimited keys", "Preview models", "90-day history", "Usage exports", "Email support, 1 business day"]},
    {"name": "Enterprise", "price": "Custom", "unit": "", "note": "Volume pricing and terms", "cta": "Talk to sales", "href": "/contact",
     "features": ["Everything in Scale", "SSO and SCIM", "Audit logs", "Custom retention", "Named support engineer", "99.95% uptime SLA"]},
]

PRICING_COMPARISON = [
    ("Usage", None),
    ("Token discount", ["List price", "20% off", "Custom"]),
    ("API keys", ["10", "Unlimited", "Unlimited"]),
    ("Requests per minute", ["600", "6,000", "Custom"]),
    ("Models", None),
    ("dumb-1, dumb-1-mini", [True, True, True]),
    ("dumb-1-long (preview)", [False, True, True]),
    ("Dedicated capacity", [False, False, True]),
    ("Data", None),
    ("Conversation history", ["7 days", "90 days", "Custom"]),
    ("Usage exports", [False, True, True]),
    ("Audit logs", [False, False, True]),
    ("Security and support", None),
    ("SSO and SCIM", [False, False, True]),
    ("Support", ["Community", "Email", "Named engineer"]),
    ("Uptime SLA", [False, False, "99.95%"]),
]

PRICING_FAQ = [
    ("How are tokens counted?", "Prompt and completion tokens both count. Every response includes a usage block, and the dashboard totals it per key and per day."),
    ("Is there a free tier?", "New accounts get $5 in credit. After that you pay list price per token on Pay as you go."),
    ("Can I set a spend limit?", "Spend limits are on our roadmap. For now, watch the usage page and rotate keys you no longer need."),
    ("Do you train on my data?", "No. Requests are used to answer you and kept for the history period of your plan."),
    ("What happens when a model is retired?", "We announce retirements at least 90 days ahead on the changelog and by email, and suggest a replacement."),
    ("Can I pay by invoice?", "Yes, on Scale and Enterprise. Pay as you go accounts pay by card."),
    ("Do unused credits roll over?", "Promotional credit expires after 12 months. Prepaid credit on Enterprise doesn't expire."),
    ("Where is data processed?", "In US regions by default. Enterprise customers can choose EU processing."),
]

DOCS_NAV = [
    ("Get started", [("overview", "Overview"), ("quickstart", "Quickstart"), ("authentication", "Authentication"), ("models", "Models")]),
    ("Core API", [("chat", "Chat"), ("streaming", "Streaming"), ("tools", "Tools"), ("conversations", "Conversations")]),
    ("Operate", [("errors", "Errors"), ("rate-limits", "Rate limits"), ("usage", "Usage and billing")]),
    ("Integrate", [("sdks", "SDKs"), ("webhooks", "Webhooks")]),
]
DOCS_PAGES = {slug: title for _, pages in DOCS_NAV for slug, title in pages}
DOCS_ORDER = [slug for _, pages in DOCS_NAV for slug, _ in pages]

TEAM_MEMBERS = [
    ("Dana Ruiz", "dev@sample-labs.example", "Owner", "Active", "2026-09-14"),
    ("Priya Natarajan", "priya@sample-labs.example", "Developer", "Active", "2026-09-20"),
    ("Marcus Lee", "marcus@sample-labs.example", "Developer", "Active", "2026-10-03"),
    ("Elif Kaya", "elif@sample-labs.example", "Billing", "Active", "2026-10-11"),
    ("Jonah Park", "jonah@sample-labs.example", "Developer", "Invited", "2026-12-01"),
]

INVOICES = [
    ("INV-2026-0012", "Dec 1, 2026", "Nov 2026", 148.20, "Paid"),
    ("INV-2026-0011", "Nov 1, 2026", "Oct 2026", 121.75, "Paid"),
    ("INV-2026-0010", "Oct 1, 2026", "Sep 2026", 64.10, "Paid"),
    ("INV-2026-0009", "Sep 15, 2026", "Setup", 0.00, "Paid"),
]


def daily_usage(days: int = 180) -> list[dict]:
    generator = random.Random(7)
    today = date(2026, 12, 4)
    rows = []
    for offset in range(days - 1, -1, -1):
        day = today - timedelta(days=offset)
        weekday_factor = 0.55 if day.weekday() >= 5 else 1.0
        trend = 0.35 + (days - 1 - offset) / days
        requests = int(generator.randint(1800, 2600) * weekday_factor * trend * 1.6)
        if offset == 6:
            requests *= 3
        tokens = requests * generator.randint(380, 520)
        mini_share = generator.uniform(0.25, 0.4)
        cost_full = tokens * (1 - mini_share) / 1000 * 0.004 * 0.9
        cost_mini = tokens * mini_share / 1000 * 0.001
        rows.append({
            "date": day.isoformat(), "requests": requests, "tokens": tokens,
            "cost": round(cost_full + cost_mini, 2), "cost_full": round(cost_full, 2), "cost_mini": round(cost_mini, 2),
        })
    return rows
