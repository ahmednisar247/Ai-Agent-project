import asyncio

from rich.console import Console
from rich.prompt import Prompt

from agent.approval import ApprovalGate
from agent.graph import build_graph
from agent.router import route_toolkits
from agent.toolkits.registry import ToolkitRegistry

console = Console()


async def main() -> None:
    gate = ApprovalGate()

    # The registry opens each toolkit's backend only when a task needs it,
    # and keeps it open (so the browser keeps its page) until we exit.
    async with ToolkitRegistry() as registry:
        graph = build_graph(registry, gate)
        config = {"configurable": {"thread_id": "cli"}, "recursion_limit": 40}

        console.print(f"[green]Ready.[/green] Toolkits available: {', '.join(registry.enabled())}. "
                      "Type 'exit' to quit.")
        while True:
            task = await asyncio.to_thread(Prompt.ask, "\n[bold]You[/bold]")
            if task.strip().lower() in {"exit", "quit"}:
                break
            if not task.strip():
                continue
            gate.reset_task()
            try:
                names = await route_toolkits(task, registry)
                console.print(f"[dim]router chose: {names or 'no toolkit'}[/dim]")
                for n in names:
                    await registry.activate(n)
                await graph.ainvoke(
                    {"messages": [("user", task)], "active_toolkits": names}, config
                )
            except KeyboardInterrupt:
                console.print("[red]Task interrupted.[/red]")
            except Exception as e:
                console.print(f"[red]Error:[/red] {type(e).__name__}: {e}")


if __name__ == "__main__":
    asyncio.run(main())
