# HTTPBin MCP Experiment Skill

Use this skill when the user asks to run the HTTPBin token experiment using the MCP scenario.

## Goal

Fetch data from HTTPBin using the configured MCP tool.

This scenario represents:

- instructions embedded in a skill
- external capability provided by MCP
- the skill acting as a playbook
- MCP acting as the tool connection

## Required MCP tool

Use the MCP tool named:

`httpbin_get`

## Strict rules

- Use the `httpbin_get` MCP tool.
- Do not use curl.
- Do not use a terminal fetch command.
- Use the exact target URL provided by the user.
- Record the MCP tool name.
- Record the MCP input.
- Record response character count.
- Estimate response tokens using: `estimated_tokens = ceil(character_count / 4)`.
- Save the result to `experiments/scenario-b-skill-mcp.md`.

## Required output format

Write the scenario result as Markdown:

```md
# Scenario B: Skill + MCP

## Method

Skill-guided fetch using MCP tool.

## Target URL

<url>

## MCP tool used

httpbin_get

## MCP input

<json input>

## Response summary

<summary>

## Measurements

| Metric | Value |
|---|---:|
| Response characters | <number> |
| Estimated response tokens | <number> |
| Tool used | httpbin_get |
| MCP used | Yes |
```

## Interpretation

This scenario shows how the skill can stay focused on workflow while MCP provides the external capability.
