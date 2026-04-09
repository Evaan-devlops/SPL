# Agent Rules

1. Bounded tool usage
- Agent may call only tools declared in a registry.
- Block ad-hoc tool execution.

2. Explicit tool schemas
- Each tool requires validated input/output schema.
- Reject tool calls with invalid payloads.

3. Orchestrator loop guardrails
- Use max iteration limits.
- Track iteration count and stop with explicit status.

4. Tool failure safety
- Catch tool exceptions and return structured tool errors.
- Agent should decide fallback or stop, never crash silently.

5. Observability
- Log every tool call, result status, and latency.
- Include correlation ID per run.
- Keep traces easy to inspect during debugging.
