# HTTPBin Curl Experiment Skill

Use this skill when the user asks to run the HTTPBin token experiment using the skill-only, manual, terminal, curl, or non-MCP scenario.

## Goal

Fetch data from HTTPBin without using MCP.

This scenario represents:

- instructions embedded in a skill
- manual execution using curl or Node fetch
- no external MCP tool invocation

## Strict rules

- Do not use MCP tools.
- Use curl, Node fetch, or a local script.
- Use the exact target URL provided by the user.
- Record the method used.
- Record the command or script used.
- Record response character count.
- Estimate response tokens using: `estimated_tokens = ceil(character_count / 4)`.
- Save the result to `experiments/scenario-a-skill-curl.md`.

## Required output format

Write the scenario result as Markdown:

```md
# Scenario A: Skill-only / curl

## Method

Skill-only manual fetch using curl or Node fetch.

## Target URL

<url>

## Command used

<command>

## Response summary

<summary>

## Measurements

| Metric | Value |
|---|---:|
| Response characters | <number> |
| Estimated response tokens | <number> |
| Tool used | None |
| MCP used | No |
```

## Interpretation

This scenario shows how much instruction and response content is needed when the skill itself explains the workflow and the agent performs the fetch manually.
