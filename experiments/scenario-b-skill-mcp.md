# Scenario B — Skill + MCP

**Date:** 2026-05-08

## MCP Tool

| Field | Value |
|---|---|
| Tool name | `mcp_httpbin-lab_httpbin_get` |
| Input | `{"url": "https://httpbin.org/get?source=copilot-token-lab&mode=test"}` |

## Response

```json
{
  "args": {
    "mode": "test",
    "source": "copilot-token-lab"
  },
  "headers": {
    "Accept-Encoding": "identity",
    "Host": "httpbin.org",
    "User-Agent": "Python-urllib/3.10",
    "X-Amzn-Trace-Id": "Root=1-69fdc5b7-4b3b8da84afdec257c547aa5"
  },
  "origin": "51.154.22.90",
  "url": "https://httpbin.org/get?source=copilot-token-lab&mode=test"
}
```

## Token Estimate

| Metric | Value |
|---|---|
| Response character count | 368 |
| Estimated tokens (`ceil(chars / 4)`) | 92 |

## Notes

- Used the configured MCP tool `httpbin_get` (no curl or terminal commands).
- The MCP server returned status 200 with structured metadata (status, headers, body, character count, estimated tokens).
- Token estimate is a rough approximation; actual billing tokens may differ.
