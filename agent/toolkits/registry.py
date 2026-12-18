import json
from contextlib import AsyncExitStack
from dataclasses import dataclass
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_mcp_adapters.tools import load_mcp_tools

from agent.mcp_client import load_server_config

TOOLKITS_PATH = Path(__file__).resolve().parents[2] / "toolkits.json"


@dataclass
class Toolkit:
    name: str
    description: str
    enabled: bool
    source: dict
    read_only: set
    blocked: set
    one_at_a_time: set
    tools: list | None = None  # filled in when the toolkit is first activated

    @property
    def policy(self) -> dict:
        return {
            "read_only": self.read_only,
            "blocked": self.blocked,
            "one_at_a_time": self.one_at_a_time,
        }


class ToolkitRegistry:
    def __init__(self) -> None:
        raw = json.loads(TOOLKITS_PATH.read_text())
        self.toolkits: dict[str, Toolkit] = {
            name: Toolkit(
                name=name,
                description=cfg["description"],
                enabled=cfg.get("enabled", True),
                source=cfg["source"],
                read_only=set(cfg.get("read_only", [])),
                blocked=set(cfg.get("blocked", [])),
                one_at_a_time=set(cfg.get("one_at_a_time", [])),
            )
            for name, cfg in raw.items()
        }
        self._stack = AsyncExitStack()
        self._mcp = MultiServerMCPClient(load_server_config())

    async def __aenter__(self):
        return self

    async def __aexit__(self, *exc):
        await self._stack.aclose()

    def enabled(self) -> list[str]:
        return [n for n, t in self.toolkits.items() if t.enabled]

    def catalog(self) -> str:
        """One line per enabled toolkit; this is all the router sees."""
        return "\n".join(f"- {n}: {self.toolkits[n].description}" for n in self.enabled())

    async def activate(self, name: str) -> None:
        """Start the toolkit's backend (once) and load its tools."""
        tk = self.toolkits[name]
        if not tk.enabled:
            raise ValueError(f"Toolkit '{name}' is disabled")
        if tk.tools is not None:
            return
        if tk.source["type"] == "mcp":
            session = await self._stack.enter_async_context(
                self._mcp.session(tk.source["server"])
            )
            tk.tools = await load_mcp_tools(session)
        elif tk.source["type"] == "python":
            import importlib
            tk.tools = importlib.import_module(tk.source["module"]).get_tools()
        else:
            raise ValueError(f"Unknown toolkit source: {tk.source}")

    def tools_of(self, name: str) -> list:
        tk = self.toolkits.get(name)
        return (tk.tools or []) if tk and tk.enabled else []
