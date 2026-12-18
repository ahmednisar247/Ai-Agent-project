import asyncio
import json
from pathlib import Path

from langchain_mcp_adapters.client import MultiServerMCPClient

CONFIG_PATH = Path(__file__).resolve().parent.parent / "mcp_servers.json"


def load_server_config() -> dict:
    return json.loads(CONFIG_PATH.read_text())


async def load_tools():
    """Start the MCP servers listed in mcp_servers.json and return their tools."""
    client = MultiServerMCPClient(load_server_config())
    return await client.get_tools()


if __name__ == "__main__":
    tools = asyncio.run(load_tools())
    print(f"{len(tools)} tools loaded:")
    for t in tools:
        print(f"- {t.name}")
