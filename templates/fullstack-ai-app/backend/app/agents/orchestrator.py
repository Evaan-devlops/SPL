from app.agents.tools import ToolRegistry


class AgentOrchestrator:
    def __init__(self, max_iterations: int = 4) -> None:
        self.max_iterations = max_iterations
        self.tools = ToolRegistry()

    def run(self, objective: str) -> dict[str, str]:
        steps = 0
        notes: list[str] = []

        while steps < self.max_iterations:
            steps += 1
            notes.append(f"iteration={steps} objective={objective}")
            if steps >= 2:
                return {"status": "completed", "summary": "Agent finished within bounds."}

        return {"status": "stopped", "summary": "Max iterations reached."}
