# Scenario A — Skill-Only (curl)

**Date:** 2026-05-08

## Curl Command

```bash
curl -s "https://httpbin.org/get?source=copilot-token-lab&mode=test"
```

## Response

```json
{
  "args": {
    "mode": "test",
    "source": "copilot-token-lab"
  },
  "headers": {
    "Accept": "*/*",
    "Host": "httpbin.org",
    "User-Agent": "curl/7.81.0",
    "X-Amzn-Trace-Id": "Root=1-69fdc583-6ab9fb30695e8d566cfa26c7"
  },
  "origin": "51.154.22.90",
  "url": "https://httpbin.org/get?source=copilot-token-lab&mode=test"
}
```

## Token Estimate

| Metric | Value |
|---|---|
| Response character count | 347 |
| Estimated tokens (`ceil(chars / 4)`) | 87 |

## Notes

- No MCP tools were used (per Scenario A rules).
- Token estimate is a rough approximation; actual billing tokens may differ.
