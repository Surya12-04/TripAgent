# TripAgent Architecture

This document describes the current workflow implemented in `graph.py`, with integrations configured in `mcp_client.py`.

## System diagram

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Frontend]
    UI --> G[LangGraph Workflow]
    G --> S[Supervisor Agent]
    S --> R{Selected-agent router}

    R -->|when selected| F[Flight Agent]
    R -->|when selected| H[Hotel Agent]
    R -->|when selected| W[Weather Agent]
    R -->|when selected| B[Budget Agent]
    R -->|no specialist selected| I[Itinerary Agent]

    F -->|next selected specialist| H
    H -->|next selected specialist| W
    W -->|next selected specialist| B
    B --> I

    F -. aviation tools .-> AV[AviationStack MCP]
    H -. search tools .-> TV[Tavily MCP]
    W -. weather tools .-> WX[Custom Weather MCP]

    S -. LLM .-> LLM[Gemini or Groq / Llama]
    F -. LLM .-> LLM
    H -. LLM .-> LLM
    W -. LLM .-> LLM
    B -. LLM .-> LLM
    I -. LLM .-> LLM

    I --> HA[Human Approval / Interrupt]
    HA --> FR[Final Response Agent]
    FR --> UI

    G -. optional persistence .-> PG[(PostgreSQL Checkpointer)]
```

## Request lifecycle

1. **Input:** `frontend.py` collects a travel request and creates a thread identifier for the LangGraph invocation.
2. **Supervisor:** `supervisor_agent` performs a request guardrail check, then asks the configured LLM to extract trip constraints and select specialist agents.
3. **Conditional routing:** `graph.py` starts with the supervisor and routes to the first selected agent. The routing functions follow the configured order: flight, hotel, weather, budget, then itinerary.
4. **Specialist work:** selected agents use functions in `mcp_client.py` to access tools from configured MCP servers. Agent implementations and prompts are in `agents.py`.
5. **Itinerary:** the itinerary agent combines the available results.
6. **Human approval:** the workflow enters the `human_approval` node, which uses LangGraph's interrupt mechanism.
7. **Final response:** after the approval step resumes, the final-response agent produces the response rendered by Streamlit.

## Main components

| Component | Responsibility |
|---|---|
| `frontend.py` | Streamlit input, thread setup, graph invocation, and result rendering |
| `graph.py` | StateGraph definition, conditional routing, optional PostgreSQL checkpointer |
| `agents.py` | Supervisor, specialist, approval, and final-response agent logic |
| `state.py` | Shared state schema passed through the graph |
| `config.py` | Environment variables and Gemini/Groq LLM selection |
| `mcp_client.py` | MCP connections and tool invocation wrappers |
| `aviationstack-mcp/` | Local AviationStack MCP package launched over stdio |
| `weather-mcp-server.py` | Custom weather MCP server launched over stdio |

## MCP integrations

The MCP client currently configures:

- **Tavily:** remote Streamable HTTP MCP endpoint for search.
- **AviationStack:** local Python MCP package launched through stdio.
- **Weather:** local custom Python MCP server launched through stdio.

The tools are discovered and cached by the MCP client before being invoked by the agent functions.

## LLM provider configuration

The provider is selected using `LLM_MODEL`:

- Model names beginning with `gemini` use `GOOGLE_API_KEY`.
- Model names beginning with `llama` use `GROQ_API_KEY`.

Provider rate limits and API quotas can affect a planning run.

## Persistence

When `DATABASE_URL` is configured, `graph.py` creates a psycopg connection, initializes `PostgresSaver`, and compiles the graph with checkpointing.

When `DATABASE_URL` is unset, the graph is compiled without the PostgreSQL checkpointer. The current Render deployment is configured without this optional database setting, so PostgreSQL-backed checkpoint persistence is disabled there.
