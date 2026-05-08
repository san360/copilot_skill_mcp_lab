from __future__ import annotations

import json
import math
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, List

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent.resolve()
EXPERIMENTS = ROOT / "experiments"
SKILL_A = ROOT / ".github" / "skills" / "httpbin-curl-skill" / "SKILL.md"
SKILL_B = ROOT / ".github" / "skills" / "httpbin-mcp-skill" / "SKILL.md"
PROMPT_FILE = ROOT / ".github" / "prompts" / "run-httpbin-experiment.prompt.md"
RESULTS_FILE = EXPERIMENTS / "results.md"

EXPERIMENTS.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Debug-log discovery and parsing
# ---------------------------------------------------------------------------

def _find_workspace_storage_root() -> Path:
    """Return the VS Code workspace-storage base for the current workspace."""
    home = Path.home()
    return home / ".vscode-server" / "data" / "User" / "workspaceStorage"


def discover_debug_log_dirs() -> List[Path]:
    """Return all Copilot Chat debug-log session dirs sorted newest-first."""
    base = _find_workspace_storage_root()
    dirs: List[Path] = []
    if not base.exists():
        return dirs
    for ws in base.iterdir():
        log_root = ws / "GitHub.copilot-chat" / "debug-logs"
        if log_root.is_dir():
            for session_dir in log_root.iterdir():
                main = session_dir / "main.jsonl"
                if main.is_file():
                    dirs.append(session_dir)
    dirs.sort(key=lambda d: (d / "main.jsonl").stat().st_mtime, reverse=True)
    return dirs


def parse_session_log(session_dir: Path) -> Dict:
    """Parse a Copilot Chat debug-log session into structured turn data."""
    main_file = session_dir / "main.jsonl"
    entries = []
    with open(main_file, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if line:
                entries.append(json.loads(line))

    turns: List[Dict] = []
    current_turn = None
    for entry in entries:
        entry_type = entry.get("type", "")
        attrs = entry.get("attrs", {})
        name = entry.get("name", "")

        if entry_type == "turn_start":
            current_turn = {
                "turnId": attrs.get("turnId", "?"),
                "llm_calls": [],
                "tool_calls": [],
            }
        elif entry_type == "turn_end" and current_turn is not None:
            turns.append(current_turn)
            current_turn = None
        elif current_turn is not None:
            if "inputTokens" in attrs:
                current_turn["llm_calls"].append({
                    "model": name,
                    "inputTokens": attrs["inputTokens"],
                    "outputTokens": attrs["outputTokens"],
                    "cachedTokens": attrs.get("cachedTokens", 0),
                    "maxTokens": attrs.get("maxTokens", 0),
                })
            if entry_type == "tool_call":
                current_turn["tool_calls"].append(name)

    # Aggregate
    total_input = sum(c["inputTokens"] for t in turns for c in t["llm_calls"])
    total_output = sum(c["outputTokens"] for t in turns for c in t["llm_calls"])
    total_cached = sum(c["cachedTokens"] for t in turns for c in t["llm_calls"])
    total_llm_calls = sum(len(t["llm_calls"]) for t in turns)
    all_tools = [tc for t in turns for tc in t["tool_calls"]]
    model_name = ""
    if turns and turns[0]["llm_calls"]:
        model_name = turns[0]["llm_calls"][0].get("model", "")
    mtime = datetime.fromtimestamp(main_file.stat().st_mtime).isoformat(timespec="seconds")

    return {
        "session_dir": str(session_dir),
        "session_id": session_dir.name,
        "modified": mtime,
        "model": model_name,
        "turn_count": len(turns),
        "llm_call_count": total_llm_calls,
        "total_input_tokens": total_input,
        "total_output_tokens": total_output,
        "total_cached_tokens": total_cached,
        "total_tokens": total_input + total_output,
        "tool_call_count": len(all_tools),
        "tool_calls": all_tools,
        "has_mcp_tool": any("mcp_" in tc for tc in all_tools),
        "has_terminal": any(tc in ("run_in_terminal", "send_to_terminal") for tc in all_tools),
        "turns": turns,
    }


def turns_to_dataframe(turns: List[Dict]) -> pd.DataFrame:
    """Convert parsed turns into a DataFrame for display."""
    rows = []
    for t in turns:
        input_t = sum(c["inputTokens"] for c in t["llm_calls"])
        output_t = sum(c["outputTokens"] for c in t["llm_calls"])
        cached_t = sum(c["cachedTokens"] for c in t["llm_calls"])
        tools = ", ".join(t["tool_calls"]) if t["tool_calls"] else "—"
        rows.append({
            "Turn": t["turnId"],
            "LLM Calls": len(t["llm_calls"]),
            "Input Tokens": input_t,
            "Output Tokens": output_t,
            "Cached Tokens": cached_t,
            "Total Tokens": input_t + output_t,
            "Tools Used": tools,
        })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def estimate_tokens(text: str) -> int:
    return math.ceil(len(text or "") / 4)


def read_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8", errors="replace")


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def file_stats(path: Path) -> Dict[str, int | str]:
    text = read_text(path)
    return {
        "file": str(path.relative_to(ROOT)),
        "characters": len(text),
        "estimated_tokens": estimate_tokens(text),
        "exists": "yes" if path.exists() else "no",
    }


# ---------------------------------------------------------------------------
# Report generation
# ---------------------------------------------------------------------------

def generate_report(scenario_a: Dict | None, scenario_b: Dict | None, url: str) -> str:
    ts = datetime.now().isoformat(timespec="seconds")

    def _section(label: str, data: Dict | None) -> str:
        if data is None:
            return f"### {label}\n\nNo session selected.\n"
        lines = [
            f"### {label}",
            "",
            f"- **Model:** {data['model']}",
            f"- **Turns:** {data['turn_count']}",
            f"- **LLM calls:** {data['llm_call_count']}",
            f"- **Total input tokens:** {data['total_input_tokens']:,}",
            f"- **Total output tokens:** {data['total_output_tokens']:,}",
            f"- **Total cached tokens:** {data['total_cached_tokens']:,}",
            f"- **Total tokens (input + output):** {data['total_tokens']:,}",
            f"- **Tool calls:** {data['tool_call_count']}",
            f"- **Uses MCP:** {'Yes' if data['has_mcp_tool'] else 'No'}",
            f"- **Uses terminal:** {'Yes' if data['has_terminal'] else 'No'}",
            "",
        ]
        return "\n".join(lines)

    a_in = scenario_a["total_input_tokens"] if scenario_a else "—"
    a_out = scenario_a["total_output_tokens"] if scenario_a else "—"
    a_cached = scenario_a["total_cached_tokens"] if scenario_a else "—"
    a_total = scenario_a["total_tokens"] if scenario_a else "—"
    a_tools = scenario_a["tool_call_count"] if scenario_a else "—"
    b_in = scenario_b["total_input_tokens"] if scenario_b else "—"
    b_out = scenario_b["total_output_tokens"] if scenario_b else "—"
    b_cached = scenario_b["total_cached_tokens"] if scenario_b else "—"
    b_total = scenario_b["total_tokens"] if scenario_b else "—"
    b_tools = scenario_b["tool_call_count"] if scenario_b else "—"

    report = f"""# Skill vs MCP Token Lab — Actual Token Usage

Generated: {ts}

Target URL: `{url}`

## Comparison

| Metric | Scenario A (curl) | Scenario B (MCP) |
|---|---:|---:|
| Total input tokens | {a_in} | {b_in} |
| Total output tokens | {a_out} | {b_out} |
| Total cached tokens | {a_cached} | {b_cached} |
| **Total tokens (in + out)** | **{a_total}** | **{b_total}** |
| Tool calls | {a_tools} | {b_tools} |

> Token counts are from VS Code Copilot Chat debug logs (`inputTokens`, `outputTokens`, `cachedTokens`).
> These reflect actual model usage, not estimates.

{_section("Scenario A: skill-only curl", scenario_a)}
{_section("Scenario B: skill + MCP", scenario_b)}

## Interpretation

- **Input tokens** = prompt tokens sent to the model (system prompt + conversation + tool schemas + tool results).
- **Output tokens** = completion tokens generated by the model.
- **Cached tokens** = portion of input tokens served from cache (reducing latency, not billed as new).
- **Total tokens** = input + output — the full context consumed per scenario.

MCP adds tool-schema tokens to input and structured tool-result tokens, but removes the need for terminal command output parsing. The trade-off depends on task complexity.

## Rule of thumb

- Use a **skill** when Copilot needs to know the workflow.
- Use **MCP** when Copilot needs to access or operate an external system.
- Use **skill + MCP** when Copilot needs both a playbook and a real tool.
"""
    write_text(RESULTS_FILE, report)
    return report


# ---------------------------------------------------------------------------
# Streamlit UI
# ---------------------------------------------------------------------------

st.set_page_config(page_title="Copilot Skill vs MCP Token Lab", layout="wide")
st.title("Copilot Skill vs MCP Token Lab")
st.caption("Compare actual token usage between skill-only (curl) and skill + MCP workflows using Copilot Chat debug logs.")

with st.sidebar:
    st.header("Settings")
    target_url = st.text_input("Target URL", value="https://httpbin.org/get?source=copilot-token-lab&mode=test")
    st.markdown("---")
    st.subheader("How to use")
    st.markdown("""
1. Run **Scenario A** in Copilot Chat:
   > *Run the HTTPBin experiment Scenario A using curl*
2. Run **Scenario B** in a **new** Copilot Chat session:
   > *Run the HTTPBin experiment Scenario B using MCP*
3. Click **Refresh sessions** below to load the debug logs.
4. Assign each session to its scenario in the **Compare** tab.
""")

st.info(
    "This app reads VS Code Copilot Chat debug logs (JSONL) to extract actual token counts per scenario. "
    "It does not display raw prompts or responses — only aggregated metrics."
)

# Discover sessions
if "sessions" not in st.session_state:
    st.session_state.sessions = []

if st.sidebar.button("Refresh sessions"):
    dirs = discover_debug_log_dirs()
    st.session_state.sessions = [parse_session_log(d) for d in dirs]
    st.sidebar.success(f"Found {len(st.session_state.sessions)} session(s)")

sessions = st.session_state.sessions

tabs = st.tabs(["Sessions", "Compare", "Per-turn detail", "File estimates", "Guide"])

# ---- Tab 1: Sessions overview ----
with tabs[0]:
    st.subheader("Copilot Chat debug-log sessions")
    if not sessions:
        st.warning("No sessions found. Click **Refresh sessions** in the sidebar.")
    else:
        overview_rows = []
        for s in sessions:
            overview_rows.append({
                "Session ID": s["session_id"][:12] + "…",
                "Modified": s["modified"],
                "Model": s["model"],
                "Turns": s["turn_count"],
                "Input Tokens": s["total_input_tokens"],
                "Output Tokens": s["total_output_tokens"],
                "Cached Tokens": s["total_cached_tokens"],
                "Total Tokens": s["total_tokens"],
                "Tool Calls": s["tool_call_count"],
                "Has MCP": "Yes" if s["has_mcp_tool"] else "No",
                "Has Terminal": "Yes" if s["has_terminal"] else "No",
            })
        st.dataframe(pd.DataFrame(overview_rows), use_container_width=True)

# ---- Tab 2: Compare ----
with tabs[1]:
    st.subheader("Scenario comparison — actual tokens")
    if not sessions:
        st.warning("Load sessions first (sidebar).")
    else:
        session_labels = [
            f"{s['session_id'][:12]}… | {s['modified']} | {s['turn_count']}t | "
            f"{'MCP' if s['has_mcp_tool'] else 'curl/terminal' if s['has_terminal'] else 'unknown'}"
            for s in sessions
        ]

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("**Scenario A (skill-only curl)**")
            idx_a = st.selectbox("Select session for Scenario A", range(len(sessions)),
                                 format_func=lambda i: session_labels[i], key="sel_a")
        with col2:
            st.markdown("**Scenario B (skill + MCP)**")
            idx_b = st.selectbox("Select session for Scenario B", range(len(sessions)),
                                 format_func=lambda i: session_labels[i], key="sel_b")

        sa = sessions[idx_a]
        sb = sessions[idx_b]

        compare_df = pd.DataFrame({
            "Metric": [
                "Total input tokens",
                "Total output tokens",
                "Total cached tokens",
                "Total tokens (in + out)",
                "LLM calls",
                "Tool calls",
                "Turns",
            ],
            "Scenario A (curl)": [
                sa["total_input_tokens"],
                sa["total_output_tokens"],
                sa["total_cached_tokens"],
                sa["total_tokens"],
                sa["llm_call_count"],
                sa["tool_call_count"],
                sa["turn_count"],
            ],
            "Scenario B (MCP)": [
                sb["total_input_tokens"],
                sb["total_output_tokens"],
                sb["total_cached_tokens"],
                sb["total_tokens"],
                sb["llm_call_count"],
                sb["tool_call_count"],
                sb["turn_count"],
            ],
        })
        compare_df["Delta (B − A)"] = compare_df["Scenario B (MCP)"] - compare_df["Scenario A (curl)"]
        st.dataframe(compare_df, use_container_width=True, hide_index=True)

        # Bar chart
        chart_df = pd.DataFrame({
            "Scenario A (curl)": [sa["total_input_tokens"], sa["total_output_tokens"], sa["total_cached_tokens"]],
            "Scenario B (MCP)": [sb["total_input_tokens"], sb["total_output_tokens"], sb["total_cached_tokens"]],
        }, index=["Input Tokens", "Output Tokens", "Cached Tokens"])
        st.bar_chart(chart_df)

        if st.button("Generate results.md", type="primary"):
            report = generate_report(sa, sb, target_url)
            st.success(f"Wrote {RESULTS_FILE.relative_to(ROOT)}")
            st.markdown(report)

        if RESULTS_FILE.exists():
            st.download_button("Download results.md", data=read_text(RESULTS_FILE),
                               file_name="results.md", mime="text/markdown")

# ---- Tab 3: Per-turn detail ----
with tabs[2]:
    st.subheader("Per-turn token breakdown")
    if not sessions:
        st.warning("Load sessions first (sidebar).")
    else:
        session_labels_detail = [
            f"{s['session_id'][:12]}… | {s['modified']} | {s['turn_count']} turns"
            for s in sessions
        ]
        idx_detail = st.selectbox("Select session", range(len(sessions)),
                                  format_func=lambda i: session_labels_detail[i], key="sel_detail")
        sel = sessions[idx_detail]
        st.markdown(f"**Model:** {sel['model']}  •  **Total tokens:** {sel['total_tokens']:,}")
        df = turns_to_dataframe(sel["turns"])
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Cumulative chart
        if not df.empty:
            st.line_chart(df.set_index("Turn")[["Input Tokens", "Output Tokens", "Cached Tokens"]])

# ---- Tab 4: File estimates ----
with tabs[3]:
    st.subheader("Skill & artifact file estimates (chars / 4)")
    stats = [
        file_stats(SKILL_A),
        file_stats(SKILL_B),
        file_stats(PROMPT_FILE),
        file_stats(EXPERIMENTS / "scenario-a-skill-curl.md"),
        file_stats(EXPERIMENTS / "scenario-b-skill-mcp.md"),
    ]
    st.dataframe(pd.DataFrame(stats), use_container_width=True)

# ---- Tab 5: Guide ----
with tabs[4]:
    st.markdown(read_text(ROOT / "docs" / "RESEARCH_AND_INSTRUCTIONS.md"))
