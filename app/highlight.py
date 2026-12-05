import html
import re

from markupsafe import Markup

TOKEN_PATTERN = re.compile(
    r"(?P<comment>#[^\n]*|//[^\n]*)"
    r"|(?P<string>\"(?:\\.|[^\"\\])*\"|'(?:\\.|[^'\\])*')"
    r"|(?P<number>\b\d+(?:\.\d+)?\b)"
    r"|(?P<keyword>\b(?:import|from|def|return|const|await|async|for|in|if|print|None|null|true|false|True|False|let|new)\b)"
    r"|(?P<command>^\s*(?:curl|pip|uv|npm|export)\b)"
    r"|(?P<flag>\s-{1,2}[A-Za-z][\w-]*)",
    re.M,
)


def highlight(code: str) -> Markup:
    parts = []
    position = 0
    for match in TOKEN_PATTERN.finditer(code):
        parts.append(html.escape(code[position:match.start()]))
        parts.append(f'<span class="token-{match.lastgroup}">{html.escape(match.group(0))}</span>')
        position = match.end()
    parts.append(html.escape(code[position:]))
    return Markup("".join(parts))
