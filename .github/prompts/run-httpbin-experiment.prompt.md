# Run HTTPBin Token Experiment

Run the HTTPBin token experiment for the selected scenario.

Target URL:
https://httpbin.org/get?source=copilot-token-lab&mode=test

Rules:

- Use only the selected scenario method.
- Scenario A uses the curl skill and must not use MCP.
- Scenario B uses the MCP skill and must not use curl.
- Write the scenario result into the correct file under `experiments/`.
- Then update `experiments/results.md` with a comparison table.
