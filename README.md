# DBS Bank OTEL POV

Proof-of-concept demonstrating how to emit traces from a LangChain agent to [LangSmith](https://smith.langchain.com/) via OpenTelemetry (OTLP).

## What it does

Runs a LangChain React agent (a knock-knock joke comedian) and exports all traces — LLM calls, tool invocations, and agent steps — to LangSmith using the OpenTelemetry SDK and OTLP HTTP exporter.

## Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) package manager
- A LangSmith account with an API key
- An OpenAI API key

## Setup

1. **Clone the repo**

   ```bash
   git clone git@github.com:andrew-langchain-gh/dbs-otel-pov.git
   cd dbs-otel-pov
   ```

2. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Fill in your API keys in `.env`:

   ```
   LANGSMITH_API_KEY="your-langsmith-api-key"
   LANGSMITH_WORKSPACE_ID="your-workspace-id"
   OPENAI_API_KEY="your-openai-api-key"
   ```

3. **Install dependencies**

   ```bash
   uv sync
   ```

## Usage

```bash
uv run python main.py
```

The agent will tell three knock-knock jokes (about programming, databases, and cloud computing) and export all traces to your LangSmith project.

## How the OTEL integration works

1. A `TracerProvider` is configured with a `BatchSpanProcessor` and an `OTLPSpanExporter` pointed at `https://api.smith.langchain.com/otel/v1/traces`.
2. LangSmith API key and project name are passed as HTTP headers for authentication and routing.
3. LangChain automatically emits spans for agent execution, tool calls, and LLM invocations.
4. `provider.force_flush()` is called before exit to ensure all spans are exported.

## Key files

| File | Description |
|---|---|
| `main.py` | OTEL setup + LangChain agent definition and execution |
| `pyproject.toml` | Project metadata and dependencies |
| `.env.example` | Template for required environment variables |
