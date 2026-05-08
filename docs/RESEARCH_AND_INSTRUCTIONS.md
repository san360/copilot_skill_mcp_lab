# Copilot Skill vs MCP Token Lab: Research, Design, and Instructions

## Goal

This lab helps you demonstrate the difference between:

1. **Skill-only/manual execution**: a skill tells Copilot how to fetch data, for example by using `curl` or Node `fetch`.
2. **Skill + MCP execution**: a skill tells Copilot when and how to use a configured MCP tool that fetches the same data.

The experiment compares the **estimated context/token footprint** and the operational differences between the two approaches.

> Important: this lab does **not** claim to expose exact internal GitHub Copilot token billing. It estimates token footprint from visible artifacts such as prompts, skill files, MCP schema text, CLI transcripts, and outputs.

---

## Research summary

### What GitHub Copilot CLI can do programmatically

GitHub Copilot CLI can run non-interactively by passing a prompt with `copilot -p "..."`, or by piping a prompt into `copilot`. This enables scripts, CI/CD workflows, and local orchestration experiments.

Useful options for this lab include:

```bash
copilot -p "Prompt goes here" -s
```

- `-p` runs a prompt in non-interactive mode.
- `-s` suppresses decoration/stats and is useful when capturing output.
- `--allow-tool=...` selectively grants tool permissions.
- `--allow-url=...` allows URL access to specific hosts.
- `--deny-tool=...` denies tools for locked-down experiments.
- `--share=PATH` exports a transcript to a Markdown file after completion. Treat transcripts as sensitive.
- `--agent=AGENT` selects a custom agent.

### Session-state research

GitHub documents that Copilot CLI stores local session data under `~/.copilot/session-state/` and also maintains a local SQLite session store. This data may include prompts, responses, tools used, and modified file details.

For this lab, the safest approach is:

1. Prefer the official `--share=PATH` transcript export when running a programmatic session.
2. Avoid reading raw `~/.copilot/session-state/` by default.
3. If you inspect session state, only show metadata unless the user explicitly opts in.
4. Redact secrets and avoid uploading session transcripts anywhere.

### Can Streamlit orchestrate two Copilot sessions?

Yes, locally, by using Python `subprocess.run()` to invoke `copilot -p ...` twice, once for each scenario.

However, this is not a deep integration with Copilot internals. It is a local test harness that:

- builds prompts,
- runs Copilot CLI commands,
- captures stdout/stderr,
- optionally exports transcript files,
- estimates token footprint,
- compares results.

### Can GitHub Copilot CLI orchestrate this itself?

Yes. You can use Copilot CLI programmatically as the execution engine. The Streamlit app acts as the operator console. The actual orchestration command is still `copilot -p ...`.

Recommended pattern:

```bash
copilot -p "Run scenario A..." \
  -s \
  --allow-tool='shell(curl:*)' \
  --allow-url='https://httpbin.org/*' \
  --share=experiments/session-a.md

copilot -p "Run scenario B..." \
  -s \
  --allow-tool='httpbin' \
  --allow-url='https://httpbin.org/*' \
  --share=experiments/session-b.md
```

Adjust `--allow-tool` for your exact MCP server name. For example, if your MCP server is configured as `httpbin-lab`, you may need:

```bash
--allow-tool='httpbin-lab'
```

or, for a specific MCP tool, depending on current CLI support:

```bash
--allow-tool='httpbin-lab(httpbin_get)'
```

---

## Experiment design

### Scenario A: skill-only/manual fetch

The skill says:

- use `curl` or Node `fetch`,
- do not use MCP,
- fetch the target URL,
- summarize the response,
- write a result file.

This tests the cost of encoding procedure in the skill and using terminal/manual execution.

### Scenario B: skill + MCP

The skill says:

- use the configured MCP tool,
- do not use `curl`,
- fetch the same URL,
- summarize the response,
- write a result file.

This tests the cost of a skill that delegates external access to a formal tool interface.

---

## What to compare

Measure these visible/proxy metrics:

| Metric | Meaning |
|---|---|
| User prompt estimated tokens | Estimated size of the prompt sent to Copilot |
| Skill estimated tokens | Estimated size of the relevant `SKILL.md` |
| MCP schema estimated tokens | Estimated size of MCP tool name/description/schema |
| Transcript estimated tokens | Estimated size of exported/copied session transcript |
| Output estimated tokens | Estimated size of final scenario result |
| Tool call count | Manual count from transcript/output |
| Terminal command count | Manual count from transcript/output |
| Wall-clock duration | How long the command took locally |

Approximation used by this lab:

```text
estimated_tokens = ceil(character_count / 4)
```

This is intentionally simple and replaceable.

---

## Important interpretation

MCP is not automatically cheaper.

- **Skill-only** may be smaller when the job is simple and the instructions are short.
- **MCP** may add tool schema and tool result context.
- **MCP** becomes valuable when you need stable external access, permissions, structured input/output, real system actions, or reusable integrations.

The right conclusion is often:

> Skills encode workflow. MCP exposes capabilities. Use both when the agent needs a playbook and a real external system connection.

---

## How to run this lab

### 1. Install requirements

```bash
pip install -r requirements.txt
```

### 2. Make sure Copilot CLI works

```bash
copilot --help
copilot -p "Say hello" -s
```

### 3. Start the Streamlit UI

```bash
streamlit run app.py
```

### 4. Run Scenario A

In the UI:

- choose **Scenario A: skill-only curl**,
- confirm command preview,
- run the command,
- inspect transcript/output,
- generate comparison report.

### 5. Run Scenario B

In the UI:

- choose **Scenario B: skill + MCP**,
- configure your MCP server name,
- run the command,
- inspect transcript/output,
- generate comparison report.

---

## Safe handling of local Copilot session state

The app includes an optional session-state metadata viewer.

By default it only shows:

- whether `~/.copilot/session-state/` exists,
- file counts,
- total size,
- latest modified timestamp.

It does **not** display raw session contents unless you modify the app. This is intentional because session files may contain prompts, responses, repository paths, secrets, internal code, URLs, and tool outputs.

Use `--share=experiments/session-a.md` and `--share=experiments/session-b.md` for a cleaner, explicit transcript capture path.

---

## Suggested demo narrative

1. "A skill is the playbook. MCP is the equipment or external service."
2. "In Scenario A, the playbook tells the worker to use curl."
3. "In Scenario B, the playbook tells the worker to use a formal tool."
4. "We keep the user task constant and change only the execution mechanism."
5. "We compare estimated visible token footprint, not private Copilot billing tokens."
6. "The result shows that MCP is not always cheaper, but it can be cleaner, safer, and more reusable."
