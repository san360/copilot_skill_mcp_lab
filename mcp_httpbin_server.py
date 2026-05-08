"""
MCP HTTPBin server.

Exposes an `httpbin_get` tool over stdio using the MCP Python SDK.
"""

import json
import math
import urllib.request
from urllib.parse import urlparse

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("httpbin-lab")

ALLOWED_HOSTS = {"httpbin.org", "www.httpbin.org"}


@mcp.tool()
def httpbin_get(url: str) -> dict:
    """Fetch a URL (intended for httpbin.org endpoints) and return status, headers, body, character count, and estimated token count."""
    parsed = urlparse(url)
    if parsed.hostname not in ALLOWED_HOSTS or parsed.scheme not in ("http", "https"):
        raise ValueError(f"Only httpbin.org URLs are allowed. Got: {url}")
    with urllib.request.urlopen(url, timeout=30) as response:
        raw = response.read().decode("utf-8", errors="replace")
        return {
            "status": response.status,
            "headers": dict(response.headers.items()),
            "body": json.loads(raw),
            "responseCharacterCount": len(raw),
            "estimatedResponseTokens": math.ceil(len(raw) / 4),
        }


if __name__ == "__main__":
    mcp.run(transport="stdio")
