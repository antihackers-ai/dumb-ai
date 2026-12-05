from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse

from app import content
from app.web import render

router = APIRouter(include_in_schema=False, default_response_class=HTMLResponse)


@router.get("/")
def home(request: Request):
    return render(request, "marketing/home.html", "home", use_cases=content.USE_CASES, customers=content.CUSTOMERS,
                  logo_wall=content.LOGO_WALL, posts=content.POSTS, news=content.NEWS)


@router.get("/platform")
def platform(request: Request):
    return render(request, "marketing/platform.html", "platform", customers=content.CUSTOMERS)


@router.get("/models")
def models_catalog(request: Request):
    return render(request, "marketing/models.html", "models")


@router.get("/models/{model_id}")
def model_detail(request: Request, model_id: str):
    model = content.MODELS_BY_ID.get(model_id)
    if model is None:
        raise HTTPException(status_code=404)
    return render(request, "marketing/model_detail.html", "models", model=model)


@router.get("/pricing")
def pricing(request: Request):
    return render(request, "marketing/pricing.html", "pricing", plans=content.PRICING_PLANS,
                  comparison=content.PRICING_COMPARISON, faq=content.PRICING_FAQ)


@router.get("/customers")
def customers(request: Request):
    return render(request, "marketing/customers.html", "customers", customers=content.CUSTOMERS, logo_wall=content.LOGO_WALL)


@router.get("/customers/{slug}")
def customer_detail(request: Request, slug: str):
    customer = content.CUSTOMERS_BY_SLUG.get(slug)
    if customer is None:
        raise HTTPException(status_code=404)
    others = [other for other in content.CUSTOMERS if other["slug"] != slug][:3]
    return render(request, "marketing/customer_detail.html", "customers", customer=customer, others=others)


@router.get("/blog")
def blog(request: Request):
    return render(request, "marketing/blog.html", "blog", posts=content.POSTS)


@router.get("/blog/{slug}")
def blog_post(request: Request, slug: str):
    post = content.POSTS_BY_SLUG.get(slug)
    if post is None:
        raise HTTPException(status_code=404)
    others = [other for other in content.POSTS if other["slug"] != slug]
    return render(request, "marketing/blog_post.html", "blog", post=post, others=others)


@router.get("/changelog")
def changelog(request: Request):
    return render(request, "marketing/changelog.html", "changelog", entries=content.CHANGELOG)


@router.get("/status")
def status(request: Request):
    components = [(name, content.uptime_bars(name)) for name in content.STATUS_COMPONENTS]
    return render(request, "marketing/status.html", "status", components=components, incidents=content.INCIDENTS)


@router.get("/careers")
def careers(request: Request):
    return render(request, "marketing/careers.html", "careers", jobs=content.JOBS)


@router.get("/about")
def about(request: Request):
    return render(request, "marketing/about.html", "about", leaders=content.LEADERS)


@router.get("/contact")
def contact(request: Request, sent: bool = False):
    return render(request, "marketing/contact.html", "contact", sent=sent)


@router.post("/contact")
def contact_submit():
    return RedirectResponse("/contact?sent=true", status_code=303)


@router.get("/signup")
def signup(request: Request):
    return render(request, "marketing/auth.html", "signup", mode="signup")


@router.get("/login")
def login(request: Request):
    return render(request, "marketing/auth.html", "login", mode="login")


@router.post("/login")
@router.post("/signup")
def sign_in():
    return RedirectResponse("/dashboard", status_code=303)


@router.get("/quickstart")
def quickstart_redirect():
    return RedirectResponse("/docs/quickstart")


@router.get("/docs")
def docs_home():
    return RedirectResponse("/docs/overview")


@router.get("/docs/{slug}")
def docs_page(request: Request, slug: str):
    if slug not in content.DOCS_PAGES:
        raise HTTPException(status_code=404)
    position = content.DOCS_ORDER.index(slug)
    previous_slug = content.DOCS_ORDER[position - 1] if position > 0 else None
    next_slug = content.DOCS_ORDER[position + 1] if position + 1 < len(content.DOCS_ORDER) else None
    return render(
        request, f"docs/{slug}.html", slug, slug=slug, title=content.DOCS_PAGES[slug],
        previous_page=(previous_slug, content.DOCS_PAGES[previous_slug]) if previous_slug else None,
        next_page=(next_slug, content.DOCS_PAGES[next_slug]) if next_slug else None,
    )
