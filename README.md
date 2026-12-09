# TripAgent — Multi-Agent AI Travel Planner

<p align="center">
  <strong>Plan a trip with a team of specialised AI agents.</strong><br/>
  A LangGraph-powered travel-planning app with MCP tool integrations and a Streamlit interface.
</p>

<p align="center">
  <a href="https://tripagent-9851.onrender.com"><img src="https://img.shields.io/badge/Live%20Demo-Open%20TripAgent-46A86B?style=for-the-badge" alt="Live demo"/></a>
  <img src="https://img.shields.io/badge/Python-3.13-blue?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.13"/>
  <img src="https://img.shields.io/badge/LangGraph-Agent%20Orchestration-1C3C3C?style=for-the-badge" alt="LangGraph"/>
  <img src="https://img.shields.io/badge/Streamlit-UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit"/>
  <img src="https://img.shields.io/badge/Docker-Containerized-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker"/>
</p>

---

## Overview

TripAgent is an AI-assisted travel-planning application that turns a natural-language travel request into a structured trip plan. A **supervisor-led LangGraph workflow** selects and routes work to specialist agents, then brings their results together into an itinerary and final response.

The application combines LLM reasoning with external tools exposed through the **Model Context Protocol (MCP)**. Streamlit provides the user interface, while Docker packages the application for deployment.

**[Open the live application](https://tripagent-9851.onrender.com)** · **[View the architecture](docs/architecture.md)**

> **Status:** Deployed on Render. External API availability and provider quotas can affect individual planning runs.

## Key capabilities

- **Supervisor routing:** validates a travel request and chooses the specialist agents required for it.
- **Flight planning:** gathers aviation-related information through the AviationStack MCP integration.
- **Hotel research:** searches for accommodation information using the Tavily MCP service.
- **Weather information:** retrieves current weather and forecast data through a custom weather MCP server.
- **Budget planning:** analyses trip constraints and affordability.
- **Itinerary generation:** combines specialist outputs into a proposed travel itinerary.
- **Human approval step:** includes a LangGraph interrupt/approval stage before the final response.
- **LLM provider selection:** supports Google Gemini and Groq/Llama configuration through environment variables.

## Screenshots

Screenshots from successful runs will be added here. Save real screenshots from the deployed app under `assets/screenshots/` and replace these placeholders.

| Application | Agent results |
|:---:|:---:|
| **Coming soon** | **Coming soon** |
| Main travel request interface | Supervisor and specialist-agent output |

| Generated itinerary | Live deployment |
|:---:|:---:|
| **Coming soon** | **Coming soon** |
| Final travel plan | Render service and deployment status |

Example image embed once the screenshot is saved:

```md
![TripAgent home screen](assets/screenshots/home.png)
```

## Architecture

TripAgent uses a supervisor-led graph. The supervisor selects the specialist agents needed for the request; LangGraph then routes through the selected specialists in this order: **flight → hotel → weather → budget → itinerary**. The workflow pauses for human approval before generating the final response.

```mermaid
flowchart TD
    U[User] --> UI[Streamlit UI]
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

    F -.-> AV[AviationStack MCP]
    H -.-> TV[Tavily MCP]
    W -.-> WX[Weather MCP]

    F -. LLM .-> LLM[Gemini or Groq / Llama]
    H -. LLM .-> LLM
    W -. LLM .-> LLM
    B -. LLM .-> LLM
    I -. LLM .-> LLM
    S -. LLM .-> LLM

    I --> A[Human Approval]
    A --> FR[Final Response Agent]
    FR --> UI
```

The router skips any specialist that the supervisor did not select. The [detailed architecture document](docs/architecture.md) explains the request lifecycle, MCP integrations, LLM configuration, and optional persistence.

## Technology stack

| Area | Technologies |
|---|---|
| Language | Python |
| Frontend | Streamlit |
| Agent orchestration | LangGraph |
| LLM integrations | LangChain, Google Gemini, Groq |
| Tool integration | Model Context Protocol (MCP), LangChain MCP Adapters |
| External services | AviationStack MCP, Tavily MCP, custom weather MCP server |
| Optional persistence | PostgreSQL with LangGraph Postgres checkpointer |
| Packaging and deployment | Docker, Render |
| Configuration | Environment variables, python-dotenv |

## Project structure

```text
TripAgent/
├── agents.py                  # Supervisor and specialist agent logic
├── graph.py                   # LangGraph workflow and routing
├── state.py                   # Shared travel state definition
├── config.py                  # LLM provider and environment configuration
├── frontend.py                # Streamlit UI and result rendering
├── mcp_client.py              # MCP server connections and tool calls
├── weather-mcp-server.py      # Custom weather MCP server
├── aviationstack-mcp/         # AviationStack MCP server package
├── tools/
│   ├── flight_tool.py
│   └── tavily_tool.py
├── requirements.txt
├── Dockerfile
├── .dockerignore
└── .gitignore
```

## Getting started

### Prerequisites

- Python 3.13 (the Docker image uses `python:3.13-slim`)
- Git
- Docker (for container execution)
- API credentials for the providers and tools you intend to use

### 1. Clone the repository

```bash
git clone https://github.com/Surya12-04/TripAgent.git
cd TripAgent
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
pip install ./aviationstack-mcp
```

### 4. Configure environment variables

Create a local `.env` file in the repository root. **Never commit this file or paste its values into issues, screenshots, or documentation.**

| Variable | Purpose |
|---|---|
| `LLM_MODEL` | Model name; use a supported Gemini model name or supported Llama model name |
| `GOOGLE_API_KEY` | Required when `LLM_MODEL` starts with `gemini` |
| `GROQ_API_KEY` | Required when `LLM_MODEL` starts with `llama` |
| `TAVILY_API_KEY` | Tavily MCP search integration |
| `AVIATION_STACK_API_KEY` | AviationStack MCP integration |
| `OPENWEATHER_API_KEY` | Custom weather MCP server |
| `DATABASE_URL` | Optional PostgreSQL connection string for LangGraph checkpointing |

Example template (replace placeholders locally; do not use them as real credentials):

```dotenv
LLM_MODEL=gemini-your-supported-model
GOOGLE_API_KEY=your_google_api_key
GROQ_API_KEY=your_groq_api_key
TAVILY_API_KEY=your_tavily_api_key
AVIATION_STACK_API_KEY=your_aviationstack_api_key
OPENWEATHER_API_KEY=your_openweather_api_key

# Optional: leave unset to run without PostgreSQL checkpoint persistence.
# DATABASE_URL=postgresql://...
```

Only configure the LLM provider key corresponding to the selected model. Provider quotas, model availability, and API access are controlled by the provider account.

### 5. Run the application

```bash
streamlit run frontend.py --server.address=0.0.0.0 --server.port=10000
```

Open [http://localhost:10000](http://localhost:10000).

## Run with Docker

Build the image from the repository root:

```bash
docker build -t tripagent .
```

Run the container with your local environment file:

```bash
docker run --rm -p 10000:10000 --env-file .env tripagent
```

Open [http://localhost:10000](http://localhost:10000).

The Dockerfile installs the root requirements, installs the local `aviationstack-mcp` package, and starts Streamlit. It uses Render's `PORT` environment variable when supplied, with `10000` as the fallback.

## Deploy on Render

TripAgent is configured for Docker-based deployment and is currently deployed at:

**[https://tripagent-9851.onrender.com](https://tripagent-9851.onrender.com)**

To create or reproduce the deployment:

1. Push the project to a GitHub repository.
2. In Render, create a **Web Service** and connect the repository.
3. Select the `main` branch and **Docker** runtime.
4. Leave Root Directory blank (the Dockerfile is at the repository root).
5. Choose a region and compute plan appropriate for your needs.
6. Add the required environment variables in Render's Environment Variables section. Do not commit or upload `.env` to GitHub.
7. Deploy and inspect the service logs.

Render supplies the `PORT` environment variable to the container. The Dockerfile uses it for the Streamlit server port.

## Configuration notes

- If `DATABASE_URL` is set, the graph configures a PostgreSQL checkpointer via `PostgresSaver`.
- If `DATABASE_URL` is not set, the graph runs without PostgreSQL checkpoint persistence.
- The selected LLM provider is controlled by `LLM_MODEL`: Gemini model names use `GOOGLE_API_KEY`, while Llama model names use `GROQ_API_KEY`.

## Limitations

- External API responses depend on provider availability, plan permissions, rate limits, and quotas.
- AviationStack endpoints available to the application depend on the API subscription. The app should not be treated as a flight-booking service.
- Without `DATABASE_URL`, LangGraph PostgreSQL checkpoint persistence is disabled.
- Render free services may spin down after inactivity and can take time to respond to the first request after sleeping.
- Recommendations are planning assistance; verify schedules, prices, visa rules, and reservations with the relevant providers before travel.

## Future improvements

- Add resilient LLM fallback and retry handling for provider quota errors.
- Add persistent conversation checkpoints using a hosted PostgreSQL database.
- Improve structured validation and presentation of external tool results.
- Add automated tests for graph routing and MCP integration.
- Add real application screenshots and a short product walkthrough.

## Security

- Keep API keys in environment variables or a local `.env` file.
- Never commit `.env`, credentials, tokens, or private database URLs.
- Rotate any credential that is accidentally exposed.
- Use least-privilege provider keys and monitor usage.

## License

No project-level license has been specified yet. Contact the repository owner before reusing or redistributing this project.
