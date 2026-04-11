# Agent Prompt

> **Required reading before implementing:** `rules/agent-rules.md` (constraints), `docs/agent-pattern.md` (code shapes), `docs/ai-app-checklist.md` (LLM feature checklist).

Design agent workflows with clear guardrails.

Required architecture:

1. Orchestrator
- Central loop controlling task execution.
- Explicit state transitions (plan, act, observe, finish).

2. Tool registry
- Register allowed tools explicitly.
- Block undeclared tool execution by default.

3. Tool schemas
- Define structured input/output schema per tool.
- Validate tool inputs before execution.

4. Max iteration limit
- Enforce hard cap on loop iterations.
- Return partial/failure result when cap is reached.

5. Logging and observability
- Log tool calls, durations, and failures.
- Include trace IDs for each agent run.

6. Failure handling
- Handle tool timeouts and validation errors safely.
- Provide fallback response and remediation hints.

Implementation rules:

- Keep provider-specific LLM code separate from orchestration.
- Avoid dynamic code execution.
- Keep tool side effects explicit and bounded.

Minimum outputs:

- Orchestrator module
- Tool schema definitions
- Tool execution safety wrapper
- Structured run log format
