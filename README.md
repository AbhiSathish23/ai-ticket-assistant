# AI Support Agent

IT support RAG assistant built with FastAPI, Google Gemini, and ChromaDB. It retrieves similar past tickets and generates concise troubleshooting answers.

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
| `GET` | `/health` | Health check and ticket count |
| `POST` | `/ask` | Ask with embedding retrieval + Gemini answer |
| `POST` | `/add-ticket` | Add a new ticket (`query` body + `solution` query param) |
| `POST` | `/ask-agent` | Ask via Gemini tool-calling over past tickets |

### Example

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"query": "My laptop will not power on"}'
```
