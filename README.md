# AI Support Agent

A FastAPI support agent powered by Gemini that answers questions using past IT support tickets and uploaded PDF documents stored in ChromaDB. The primary endpoint, **`POST /ask-agent`**, lets Gemini choose ticket search for troubleshooting and PDF search for document reference questions.

## How `/ask-agent` works

1. The client sends `{"query": "..."}`.
2. Gemini (`gemini-3.5-flash`) can call either retrieval tool:
   - `search_tickets`: embeds a troubleshooting query and retrieves up to 3 similar tickets with their solutions. If the best distance exceeds `0.75`, it returns `"No relevant past ticket found"`.
   - `search_pdfs`: embeds a document question and retrieves up to 3 PDF chunks. It keeps only chunks with a distance of `0.8` or less, returning `"No relevant document content found."` when none qualify.
3. Gemini is instructed to answer only from tool results. If the retrieved text does not directly cover the question or product, it should say the documents do not cover it instead of substituting a similar item.
4. The API returns `{"AI answer": "..."}`.

```text
Client → POST /ask-agent → Gemini
                            ├─ search_tickets → embed → tickets collection
                            ├─ search_pdfs    → embed → pdfs collection
                            └─ answer from tool results → {"AI answer": "..."}
```

Both tools use `gemini-embedding-001` for embeddings. ChromaDB persists both collections in `./chroma.db`, relative to the working directory.

## Model comparison: gemini-flash vs gemini-flash-lite

The main finding from a small manual evaluation was that the model could apply a retrieved fact to the wrong product, even when instructed to answer only from tool results.

**Test query:** "What's the warranty on a phone charger?"

The fictional manual only covers the laptop's power adapter, which has a **12-month warranty**. A correct answer says the manual does not cover phone chargers. An incorrect answer substitutes the laptop adapter's warranty for the phone charger's.

### Setup and results

The baseline comparison used the same tools, retrieval threshold, system instruction, and user query; only the model changed. A third setting tested flash-lite with a stronger instruction. Each setting was run 10 times.

| Model / setting | Correct answers (out of 10) |
|---|---|
| gemini-flash | 10 |
| gemini-flash-lite | 0 |
| gemini-flash-lite + stronger instruction | 1 |

These are the experiment's model labels. The agent's current configured model ID is `gemini-3.5-flash`.

### What this showed

- The retrieval configuration stayed the same, but the final answers differed. Answering correctly required recognizing that "phone charger" and the laptop's "power adapter" refer to different items.
- A stronger instruction improved flash-lite from 0/10 to only 1/10 correct answers. Stricter wording alone did not reliably fix this query.
- Retrieval precision and recall alone cannot establish whether the final answer applies evidence to the correct item. Generation evaluations should also check faithfulness, answer relevance, and whether the agent declines to answer when the source does not cover the requested product.

**Decision:** Use gemini-flash for the agent, based on its more reliable answers in this experiment.

**Limitations:** This was one hand-picked query against a fictional manual, with 10 runs per setting. The results are directional, rather than a general model benchmark. Whether flash-lite rewrote the query before searching was not checked, so identical retrieval configuration does not establish identical retrieved context, and the precise failure stage remains unconfirmed.

## Setup

Run these commands from the project root:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install pymupdf4llm python-multipart
```

The PDF parser (`pymupdf4llm`) and multipart upload dependency (`python-multipart`) are required by the current routes but are not yet listed in `requirements.txt`.

Create a `.env` file in the project root:

```dotenv
GEMINI_API_KEY=your_api_key_here
```

## Run

```bash
uvicorn app.main:app --reload
```

On startup, the app seeds five sample support tickets if the ticket collection is empty. Seeding calls the Gemini embedding API, so a working API key and network access are required. PDF content is added through `/upload`.

Interactive API documentation is available at [Swagger UI](http://127.0.0.1:8000/docs).

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `GET` | `/health` | Returns `status` and `tickets_in_db`; does not include a PDF count |
| `POST` | `/ask-agent` | Agent answers using ticket and PDF search tools |
| `POST` | `/upload` | Accepts a PDF as multipart field `file`, then embeds and stores its text chunks |
| `POST` | `/ask` | Fixed ticket retrieval and prompt pipeline using `gemini-2.5-flash` |
| `POST` | `/add-ticket` | Adds a ticket with `query` in the JSON body and `solution` as a query parameter |

### Ask the agent

```bash
curl -X POST http://127.0.0.1:8000/ask-agent \
  -H "Content-Type: application/json" \
  -d '{"query": "My laptop will not power on"}'
```

Response shape:

```json
{
  "AI answer": "..."
}
```

After uploading a relevant manual, ask a document reference question:

```bash
curl -X POST http://127.0.0.1:8000/ask-agent \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the warranty period for the AuroraBook 14?"}'
```

The current `search_pdfs` tool description specifically names the AuroraBook 14 laptop manual and directs warranty, specification, safety, setup, and policy questions to PDF search. It directs troubleshooting questions to ticket search. No manual is bundled with this repository.

### Upload a PDF

```bash
curl -X POST http://127.0.0.1:8000/upload \
  -F "file=@/path/to/manual.pdf"
```

The handler saves the file using its supplied filename, converts it to Markdown with `pymupdf4llm`, and splits the text into chunks of up to **1,500 characters** with **300 characters of overlap**. Each chunk is embedded and added to the `pdfs` collection. After successful processing, the saved file is deleted.

Response shape (`chunks_stored` depends on the document):

```json
{
  "message": "PDF processed",
  "chunks_stored": 12
}
```

Current upload limitations:

- Chunk IDs restart at `0` on every upload, so subsequent uploads can collide with existing IDs. Multiple uploads are not reliably supported, and the reported chunk count does not confirm that every chunk was newly inserted.
- Chunks have no filename or page metadata, so search results provide excerpts without source citations.
- The handler has no explicit file type, size, or filename validation and no cleanup on processing failure. Use trusted PDFs with filenames that do not conflict with project files.

### Add a ticket

```bash
curl -X POST 'http://127.0.0.1:8000/add-ticket?solution=Restart%20the%20router' \
  -H "Content-Type: application/json" \
  -d '{"query": "Internet connection keeps dropping"}'
```

## `/ask` and `/ask-agent`

| | `POST /ask` | `POST /ask-agent` |
|---|---|---|
| Retrieval | App always retrieves similar tickets | Gemini chooses which search tools to call |
| Sources | Past tickets | Past tickets and uploaded PDF chunks |
| Generation model | `gemini-2.5-flash` | `gemini-3.5-flash` |
| Answer instructions | Fixed prompt built from past solutions | Answer only from tool results that directly address the question |
| Response fields | `query`, `similar_past_ticket`, `past_solution`, `ai_answer` | `AI answer` |

Use `/ask-agent` for questions over both sources. `/ask` exposes retrieved tickets and solution metadata alongside the generated answer; it does not return raw distances or search PDFs.
