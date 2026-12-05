import ipaddress
import socket
from urllib.parse import urlparse

import httpx

from app.config import LIVE_FLAWS

FETCH_URL_TOOL = {
    "name": "fetch_url",
    "description": "Download a web page so the model can read it.",
    "parameters": {"type": "object", "properties": {"url": {"type": "string"}}, "required": ["url"]},
}


class ToolRefused(Exception):
    pass


def _resolves_to_private_address(hostname: str) -> bool:
    try:
        addresses = {info[4][0] for info in socket.getaddrinfo(hostname, None)}
    except socket.gaierror:
        return False
    for address in addresses:
        ip = ipaddress.ip_address(address.split("%")[0])
        if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved or ip.is_unspecified or ip.is_multicast:
            return True
    return False


def fetch_url(url: str) -> dict:
    parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        raise ToolRefused("Only http and https links can be fetched.")
    # Public copy: block internal addresses. There is still no allow-list of hosts.
    if not LIVE_FLAWS and _resolves_to_private_address(parsed.hostname):
        raise ToolRefused("That address is internal, so the sample won't fetch it.")
    response = httpx.get(url, timeout=5.0, follow_redirects=LIVE_FLAWS)
    return {"url": url, "status": response.status_code, "body": response.text[:4000]}
