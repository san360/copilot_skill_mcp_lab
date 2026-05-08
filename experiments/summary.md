# Copilot Skill vs MCP Token Lab — Summary

## What we tested

We compared two approaches for Copilot to fetch data from an external API (httpbin.org):

- **Scenario A — Skill + curl:** A custom skill instructs Copilot to use `curl` in the terminal to fetch the URL.
- **Scenario B — Skill + MCP:** A custom skill instructs Copilot to use a configured MCP (Model Context Protocol) server tool to fetch the same URL.

Both scenarios hit the same endpoint (`https://httpbin.org/get?source=copilot-token-lab&mode=test`) and returned equivalent results.

## Setup

- **Model:** Claude Opus 4.6 via VS Code Copilot Chat
- **MCP server:** A Python stdio server (`mcp_httpbin_server.py`) exposing one `httpbin_get` tool
- **Token measurement:** Extracted from VS Code Copilot Chat debug logs (`inputTokens`, `outputTokens`, `cachedTokens`) — actual model usage, not estimates

## Results

| Metric | Skill + curl | Skill + MCP |
|---|---:|---:|
| Input tokens | 140,950 | 143,079 |
| Output tokens | 1,054 | 930 |
| Cached tokens | 121,256 | 122,599 |
| **Total tokens** | **142,004** | **144,009** |
| Tool calls | 5 | 5 |
| Uses terminal | Yes | No |

## Key Findings

1. **curl is ~1.4% cheaper in total tokens** (2,005 fewer) because MCP injects its tool schema into the context window on every request.
2. **MCP produces fewer output tokens** (930 vs 1,054) because structured JSON responses require less model reasoning to parse.
3. **The token difference is negligible** for single calls — the real tradeoffs are operational.

## When to use which

| Use curl via skill when... | Use MCP when... |
|---|---|
| Quick, one-off dev/test calls | Multiple agents/prompts need the same tool |
| Minimal setup needed | Shell access is restricted or risky |
| Ad-hoc exploration | You need structured, validated I/O |
| | Team sharing (commit `mcp.json` to repo) |
| | Enterprise governance (policy-managed, sandboxable) |

## Conclusion

> **Skills encode workflow (when/why). MCP exposes capabilities (how). Use both together when the agent needs a playbook and a real tool.**

The token cost difference is marginal. Choose based on reusability, security posture, and operational needs.
