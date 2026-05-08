# Copilot Skill vs MCP Token Lab

A local Streamlit app for demonstrating two GitHub Copilot workflows:

1. **Skill-only/manual fetch** using `curl` or terminal execution.
2. **Skill + MCP fetch** using a configured MCP tool.

The app orchestrates two Copilot CLI runs, captures visible outputs/transcripts, estimates token footprint, and generates a comparison report.

See [`docs/RESEARCH_AND_INSTRUCTIONS.md`](docs/RESEARCH_AND_INSTRUCTIONS.md) for the full explanation.

## Install

```bash
pip install -r requirements.txt
```

## Run the UI

```bash
streamlit run app.py
```

## Token estimate method

This project uses a simple approximation:

```text
estimated_tokens = ceil(character_count / 4)
```

This is not exact GitHub Copilot billing data.

## Safety note

Do not upload Copilot session transcripts or `~/.copilot/session-state/` files to third-party services. They may contain sensitive prompts, code, tool outputs, URLs, and paths.
