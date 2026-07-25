# AI Support Agent

Gemini-powered IT support agent that answers troubleshooting questions from past tickets stored in ChromaDB. The primary API is **`POST /ask-agent`**: Gemini acts as an agent, calls a ticket-search tool when needed, and answers only from that tool’s data.

## How `/ask-agent` works

1. Client sends `{"query": "..."}`.
2. Gemini (`gemini-3.1-flash-lite`) may call the `search_tickets` tool.
3. The tool embeds the query, retrieves the top 3 similar tickets from Chroma, and returns context — or `"No relevant past ticket found"` if the best distance is greater than `0.75`.
4. Gemini answers using only that tool data (system instruction: answer from the tool, and clearly say when there is no answer).

```
Client  →  POST /ask-agent  →  Gemini
                                  │
                                  ├─ tool: search_tickets(query)
                                  │         → embed → Chroma top-3
                                  │         → context or "no match"
                                  │
                                  └─ grounded reply → {"AI answer": "..."}
```


## Why `/ask-agent` upgrades `/ask`

| | `POST /ask` | `POST /ask-agent` |
|---|---|---|
| Who drives retrieval | The app always embeds the query and queries Chroma | Gemini decides when to call `search_tickets` |
| Prompting | The app builds a fixed RAG prompt, then calls Gemini once | Gemini reasons over tool results under a system instruction |
| Grounding | Manual pipeline; response includes raw similar tickets + AI text | Agent is instructed to answer **only** from tool data, and to say clearly when nothing was found |
| Client response | Rich payload (`query`, `similar_past_ticket`, `past_solution`, `ai_answer`) | Simple payload: `{"AI answer": "..."}` |

In short: `/ask` is a **fixed retrieval → prompt → generate** pipeline. `/ask-agent` is a **tool-calling agent** — the model chooses retrieval, stays grounded in ticket data, and returns a single answer string.

## `POST /ask-agent`

**Request**

```json
{
  "query": "My laptop will not power on"
}
```

**Response**

```json
{
  "AI answer": "..."
}
```

**Examples**

```bash
# Typical support question
curl -X POST http://127.0.0.1:8000/ask-agent \
  -H "Content-Type: application/json" \
  -d '{"query": "My laptop will not power on"}'
```

```bash
# Unrelated / no matching ticket — agent should say there is no answer from past tickets
curl -X POST http://127.0.0.1:8000/ask-agent \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the capital of France?"}'
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```
GEMINI_API_KEY=your_api_key_here
```

## Run

```bash
uvicorn Support_AI_agent:app --reload
```

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Health check and ticket count in Chroma |
| `POST` | `/ask` | Manual RAG: embed → retrieve → fixed prompt → Gemini |
| `POST` | `/add-ticket` | Add a ticket (`query` in body, `solution` as query param) |

Prefer **`/ask-agent`** for agent-style, tool-grounded answers. Use `/ask` when you want the raw similar tickets and distances-style debugging payload in the response.
