---
mode: agent
description: "Run HTTPBin token experiment Scenario A using curl (no MCP)"
---

Run the HTTPBin token experiment using Scenario A (skill-only, curl).

Target URL: https://httpbin.org/get?source=copilot-token-lab&mode=test

Rules:
- Use curl to fetch the URL. Do NOT use MCP tools.
- Record the curl command used.
- Record the response character count and estimate tokens using `ceil(chars / 4)`.
- Save the result to `experiments/scenario-a-skill-curl.md`.
