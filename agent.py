"""Campus Mart customer assistant: RAG tool + MCP tool + agent."""
import asyncio
from pathlib import Path

from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain.mcp import MCPAdapter
from langchain.tools import tool
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_ollama import OllamaEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# For Gemini: CHAT_PROVIDER = "google_genai", CHAT_MODEL = a Gemini model name,
# and set the GOOGLE_API_KEY environment variable.
CHAT_MODEL = "qwen3.5:4b"
CHAT_PROVIDER = "ollama"

HERE = Path(__file__).parent
text = (HERE / "data" / "store_policy.txt").read_text(encoding="utf-8")

# TODO 1: split into chunks
chunks = RecursiveCharacterTextSplitter(chunk_size=300, chunk_overlap=50).split_text(text)

# TODO 2: embed the chunks and keep them in memory
embeddings = OllamaEmbeddings(model="nomic-embed-text")
store = InMemoryVectorStore.from_texts(chunks, embeddings)


# TODO 3: RAG tool
@tool
def search_policy(query: str) -> str:
    """Search the Campus Mart store policy: opening hours, returns, refunds,
    home delivery, payment methods, loyalty card, damaged or expired products."""
    docs = store.similarity_search(query, k=3)
    return "\n---\n".join(doc.page_content for doc in docs)


# TODO 5: system prompt
SYSTEM_PROMPT = """You are the customer assistant of Campus Mart supermarket.
Rules:
- Questions about store policy: call search_policy.
- Whether a product is in stock, or its price: call check_stock.
- If a question needs both, call both tools.
- Answer only from the tool results. Never use your own knowledge.
- If the tools do not answer the question, reply exactly:
I don't know. Please ask at the customer counter."""

QUESTIONS = [
    "Can I return an opened packet of biscuits?",
    "Is rice in stock, and what is its price?",
    "My order is Rs. 2,500. Is home delivery free?",
    "Is milk available, and can I pay with JazzCash?",
    "Who is the owner of Campus Mart?",
]


async def ask(agent, question: str) -> None:
    result = await agent.ainvoke({"messages": [{"role": "user", "content": question}]})
    messages = result["messages"]
    used = [call["name"] for m in messages for call in (getattr(m, "tool_calls", None) or [])]
    print(f"\nQuestion: {question}")
    print(f"Tools used: {used}")
    print(f"Answer: {messages[-1].text}")


# TODO 6: start the MCP server and give the agent both tools
async def main() -> None:
    async with MCPAdapter(HERE / "stock_server.py") as mcp:
        mcp_tools = await mcp.list_tools()
        agent = create_agent(
            model=init_chat_model(CHAT_MODEL, model_provider=CHAT_PROVIDER),
            tools=[search_policy, *mcp_tools],
            system_prompt=SYSTEM_PROMPT,
        )
        for question in QUESTIONS:
            await ask(agent, question)


if __name__ == "__main__":
    asyncio.run(main())
