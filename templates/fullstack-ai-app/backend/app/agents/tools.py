from collections.abc import Callable


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Callable[..., dict]] = {}

    def register(self, name: str, fn: Callable[..., dict]) -> None:
        self._tools[name] = fn

    def run(self, name: str, payload: dict) -> dict:
        if name not in self._tools:
            return {"ok": False, "error": f"Unknown tool: {name}"}
        try:
            return {"ok": True, "result": self._tools[name](**payload)}
        except Exception as exc:
            return {"ok": False, "error": str(exc)}
