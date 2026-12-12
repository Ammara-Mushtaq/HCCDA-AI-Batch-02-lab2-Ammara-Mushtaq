# Campus Mart Customer Assistant (HCCDA-AI Lab 2)

- Name: Ammara Mushtaq
- Roll number: <your roll number>
- Class: <HCCDA AI Batch 02>

## What it does
- `search_policy`: RAG tool over `data/store_policy.txt`
- `check_stock`: MCP tool served by `stock_server.py`
- The agent uses one tool, both or neither, and says it does not know when there is no answer.

## Run
    ollama pull nomic-embed-text
    ollama pull qwen3.5:4b
    python agent.py
