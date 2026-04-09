# Agent Pattern

## Core parts

- Orchestrator loop
- Tool registry
- Tool schemas
- Run state and memory
- Observability/logging
- Failure and stop conditions

## Safe loop pattern

1. Receive objective
2. Decide action/tool
3. Validate tool input
4. Execute tool
5. Capture result/error
6. Check stop condition or iterate
7. Return final structured result

## Guardrails

- Max iteration count
- Max tool timeout
- Explicit allowlist of tools
- Structured failure output
- Correlation ID per run
