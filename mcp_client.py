
import os
import sys
from pathlib import Path
from urllib.parse import quote

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient


# ============================================================
# 1. PROJECT CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

# Load environment variables from the project root.
# Render will provide environment variables independently.
load_dotenv(BASE_DIR / ".env", override=True)


# ============================================================
# 2. ENVIRONMENT VARIABLES
# ============================================================

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY")
AVIATION_STACK_API_KEY = os.getenv("AVIATION_STACK_API_KEY")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")
LLM_MODEL = os.getenv("LLM_MODEL")

# Use the current Python environment.
# Works on Windows and inside Docker.
PYTHON_EXECUTABLE = sys.executable

# Weather MCP server path
WEATHER_SERVER = BASE_DIR / "weather-mcp-server.py"


# ============================================================
# 3. MCP CLIENT CONFIGURATION
# ============================================================

client = MultiServerMCPClient(
    {

        # ----------------------------------------------------
        # TAVILY MCP SERVER
        # ----------------------------------------------------

        "tavily": {
            "transport": "streamable_http",

            "url": (
                "https://mcp.tavily.com/mcp/"
                f"?tavilyApiKey={quote(TAVILY_API_KEY or '', safe='')}"
            )
        },


        # ----------------------------------------------------
        # AVIATIONSTACK MCP SERVER
        # ----------------------------------------------------

        "aviationstack": {
            "transport": "stdio",

            "command": PYTHON_EXECUTABLE,

            "args": [
                "-m",
                "aviationstack_mcp"
            ],

            "env": {
                **os.environ,
                "AVIATION_STACK_API_KEY": (
                    AVIATION_STACK_API_KEY or ""
                )
            }
        },


        # ----------------------------------------------------
        # WEATHER MCP SERVER
        # ----------------------------------------------------

        "weather": {
            "transport": "stdio",

            "command": PYTHON_EXECUTABLE,

            "args": [
                str(WEATHER_SERVER)
            ],

            "env": {
                **os.environ,
                "OPENWEATHER_API_KEY": (
                    OPENWEATHER_API_KEY or ""
                )
            }
        }

    }
)


# ============================================================
# 4. MCP TOOLS CACHE
# ============================================================

_tools_cache = None


async def get_tools():
    global _tools_cache

    if _tools_cache is None:

        try:
            _tools_cache = await client.get_tools()

        except Exception as e:

            print("\n========== MCP CONNECTION ERROR ==========")
            print("Error type:", type(e))
            print("Error:", repr(e))

            if hasattr(e, "exceptions"):

                print("\n========== SUB EXCEPTIONS ==========")

                for i, sub in enumerate(e.exceptions):

                    print(f"\n--- Exception {i + 1} ---")
                    print("Type:", type(sub))
                    print("Error:", repr(sub))

            raise

    return _tools_cache


# ============================================================
# 5. GENERIC MCP TOOL CALLER
# ============================================================

async def call_tool(tool_name: str, args: dict = None):

    tools = await get_tools()

    tool = next(
        (
            tool for tool in tools
            if tool.name == tool_name
        ),
        None
    )

    if tool is None:

        available_tools = [
            tool.name for tool in tools
        ]

        raise ValueError(
            f"Tool '{tool_name}' not found. "
            f"Available tools: {available_tools}"
        )

    return await tool.ainvoke(args or {})


# ============================================================
# 6. TAVILY MCP TOOLS
# ============================================================

async def tavily_search(query: str):

    return await call_tool(
        "tavily_search",
        {
            "query": query
        }
    )


# ============================================================
# 7. AVIATIONSTACK MCP TOOLS
# ============================================================

async def list_airports(
    search: str = "",
    limit: int = 10
):

    return await call_tool(
        "list_airports",
        {
            "search": search,
            "limit": limit,
            "offset": 0
        }
    )


async def list_airlines(
    search: str = "",
    limit: int = 10
):

    return await call_tool(
        "list_airlines",
        {
            "search": search,
            "limit": limit,
            "offset": 0
        }
    )


# ============================================================
# 8. WEATHER MCP TOOLS
# ============================================================

async def current_weather(city: str):

    return await call_tool(
        "get_current_weather",
        {
            "city": city
        }
    )


async def forecast(city: str):

    return await call_tool(
        "get_forecast",
        {
            "city": city
        }
    )
