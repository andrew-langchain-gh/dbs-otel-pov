"""
DBS Bank POV: LangChain React Agent with LangSmith OTEL Tracing

Demonstrates emitting traces to LangSmith via OpenTelemetry.
"""

import os

from dotenv import load_dotenv

load_dotenv(override=True)

# --- OTEL setup: configure TracerProvider to export to LangSmith ---
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

langsmith_api_key = os.environ["LANGSMITH_API_KEY"]
langsmith_project = os.environ.get("LANGSMITH_PROJECT", "default")

otlp_exporter = OTLPSpanExporter(
    endpoint="https://api.smith.langchain.com/otel/v1/traces",
    headers={
        "x-api-key": langsmith_api_key,
        "Langsmith-Project": langsmith_project,
    },
    timeout=10,
)

provider = TracerProvider()
provider.add_span_processor(BatchSpanProcessor(otlp_exporter))
trace.set_tracer_provider(provider)

# --- LangChain React Agent ---
from langchain.agents import create_agent
from langchain_core.tools import tool
from langchain_openai import ChatOpenAI

@tool
def get_joke_topic(topic: str) -> str:
    """Return the topic the user wants a joke about.

    Args:
        topic: The subject for the joke (e.g. "cats", "programming")
    """
    return f"The user wants a joke about: {topic}"


KNOCK_KNOCK_TOPICS = ["programming", "databases", "cloud computing"]

def main():
    llm = ChatOpenAI(model="gpt-4.1-mini", temperature=0.7)

    agent = create_agent(
        model=llm,
        tools=[get_joke_topic],
        system_prompt=(
            "You are a comedian assistant that tells knock-knock jokes. "
            "When the user asks for a knock-knock joke, first use the "
            "get_joke_topic tool to confirm the topic, then perform a "
            "knock-knock joke as a back-and-forth conversation. Format it as:\n"
            "You: Knock knock!\n"
            "Human: Who's there?\n"
            "You: <setup>\n"
            "Human: <setup> who?\n"
            "You: <punchline>"
        ),
    )

    for i, topic in enumerate(KNOCK_KNOCK_TOPICS, 1):
        print(f"\n{'='*40}")
        print(f"Knock-Knock Joke #{i} (topic: {topic})")
        print("=" * 40)

        result = agent.invoke(
            {"messages": [{"role": "user", "content": f"Tell me a knock-knock joke about {topic}"}]},
            config={"recursion_limit": 10},
        )

        print(result["messages"][-1].content)

    # Flush spans so they are exported before the process exits
    provider.force_flush()


if __name__ == "__main__":
    main()
