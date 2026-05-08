---
mode: agent
description: "Run HTTPBin token experiment Scenario B using MCP tool (no curl)"
---

Run the HTTPBin token experiment using Scenario B (skill + MCP).

Target URL: https://httpbin.org/get?source=copilot-token-lab&mode=test

Rules:
- Use the `httpbin_get` MCP tool to fetch the URL. Do NOT use curl or terminal commands.
- Record the MCP tool name and input.
- Record the response character count and estimate tokens using `ceil(chars / 4)`.
- Save the result to `experiments/scenario-b-skill-mcp.md`.
