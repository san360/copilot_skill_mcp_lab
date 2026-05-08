# Skills with curl vs MCP Tools — Tradeoff Analysis

**Date:** 2026-05-08

## Your Lab Results at a Glance

| Dimension | Skill + curl | Skill + MCP |
|---|---|---|
| Total tokens (in + out) | 142,004 | 144,009 |
| Output tokens | 1,054 | 930 |
| Cached tokens | 121,256 | 122,599 |
| Requires terminal access | Yes | No |
| Requires MCP server running | No | Yes |
| Structured I/O | No (raw stdout) | Yes (typed JSON) |

**Key finding:** MCP was ~1.4% more expensive in total tokens but produced fewer output tokens (930 vs 1,054). The difference is negligible for a single call. The real divergence shows up in operational characteristics.

---

## When Skill + curl Wins

| Advantage | Why |
|---|---|
| **Lower setup cost** | No MCP server to write, configure, or maintain. The skill just says "run this curl command." |
| **Slightly fewer input tokens** | No tool-schema JSON injected into the context window. Curl is a built-in terminal tool that Copilot already knows. |
| **Works anywhere** | Any environment with a shell and curl — no Python, no MCP SDK, no `mcp.json`. |
| **One-off / ad-hoc tasks** | If you only need to hit an endpoint once during a session, the overhead of an MCP server isn't justified. |

### But the cost

- **Requires `run_in_terminal` / shell access.** In locked-down environments (enterprise policies, Copilot CLI `--deny-tool=shell`, sandboxed agents), this is a blocker.
- **Unstructured output.** Copilot must parse raw stdout. If the response is large, malformed, or includes ANSI codes, the model wastes tokens reasoning about formatting.
- **No input validation.** The skill describes the curl syntax in natural language; the model can misinterpret flags, forget `-s`, or inject unintended arguments.
- **Security surface.** Shell execution is a broad permission — `run_in_terminal` can run *anything*, not just curl.

---

## When Skill + MCP Wins

| Advantage | Why |
|---|---|
| **No shell required** | The MCP tool is a first-class tool call, like `read_file` or `grep_search`. No terminal needed. |
| **Typed, validated input** | The MCP tool schema enforces parameter names, types, and constraints *before* the call executes. |
| **Structured output** | Returns JSON with explicit fields (`status`, `headers`, `body`). The model doesn't waste tokens parsing raw text. |
| **Sandboxable** | VS Code supports [MCP sandboxing](https://code.visualstudio.com/docs/copilot/chat/mcp-servers) on macOS/Linux — restrict filesystem and network access per server. Shell commands can't be sandboxed this way. |
| **Reusable across agents** | Once configured, any agent, prompt file, or custom agent can call the same MCP tool without re-describing the curl syntax. |
| **Enterprise governance** | Organizations can centrally manage MCP server access via GitHub policies. Shell access is harder to control granularly. |
| **Scales with complexity** | For multi-step workflows (CRUD, paginated APIs, auth flows), an MCP server encapsulates the logic. With curl, the skill must describe every step and edge case in natural language. |

### But the cost

- **Slightly more input tokens.** The MCP tool schema (name, description, parameter JSON Schema) is injected into every request's context window.
- **Operational overhead.** You must write, run, and maintain the MCP server process.
- **Startup latency.** The server must be running before the first call.

---

## The Real Decision Framework

The token difference is a red herring at this scale (~2,000 tokens, <1.5%). The actual decision should be based on:

```
                        ┌──────────────────────────────────┐
                        │ Is this a one-off, ad-hoc call?  │
                        └──────────┬───────────────────────┘
                                   │
                          Yes ─────┼───── No
                          │                │
                    ┌─────▼─────┐   ┌──────▼──────────────────┐
                    │ Use curl  │   │ Will multiple agents or  │
                    │ via skill │   │ prompts need this tool?  │
                    └───────────┘   └──────┬──────────────────┘
                                           │
                                  Yes ─────┼───── No
                                  │                │
                            ┌─────▼─────┐   ┌─────▼────────────────┐
                            │ Use MCP   │   │ Is shell access      │
                            │           │   │ restricted/risky?    │
                            └───────────┘   └──────┬───────────────┘
                                                   │
                                          Yes ─────┼───── No
                                          │                │
                                    ┌─────▼─────┐   ┌─────▼─────┐
                                    │ Use MCP   │   │ Use curl  │
                                    └───────────┘   └───────────┘
```

## Recommendation Summary

| Scenario | Recommended Approach |
|---|---|
| Quick data fetch, dev/test, no restrictions | **Skill + curl** — simpler, no setup |
| Production agent, multiple consumers | **Skill + MCP** — structured, governed, reusable |
| Enterprise / locked-down environment | **Skill + MCP** — no shell needed, sandboxable, policy-managed |
| Complex API with auth, pagination, error handling | **Skill + MCP** — encapsulate logic in server, not in prompt |
| Team sharing the same integration | **Skill + MCP** — commit `mcp.json` to repo, everyone gets the tool |
| CI/CD or Copilot CLI automation | **Either** — depends on `--allow-tool` policy |

## The Combined Pattern

Your lab's own conclusion was spot-on:

> **Skills encode workflow. MCP exposes capabilities. Use both when the agent needs a playbook and a real tool.**

The most effective pattern is often **Skill + MCP together**:
- The **skill** (`.instructions.md` or `SKILL.md`) tells Copilot *when* and *why* to use the tool, plus any workflow steps around it.
- The **MCP server** provides the *how* — a typed, validated, sandboxed interface to the external system.

This separation of concerns means the skill stays small (low token cost) and the MCP server handles the messy external integration (structured, testable, reusable).

---

## References

- [VS Code — Add and manage MCP servers](https://code.visualstudio.com/docs/copilot/chat/mcp-servers)
- [VS Code — Tools concepts](https://code.visualstudio.com/docs/copilot/concepts/tools)
- [VS Code — Customize AI overview](https://code.visualstudio.com/docs/copilot/customization/overview)
- [Model Context Protocol — Introduction](https://modelcontextprotocol.io/introduction)
