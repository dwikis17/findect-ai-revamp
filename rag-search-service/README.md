# RAG Semantic Search and QA Service

## Quickstart

1. Create a `.env` at `rag-search-service/.env` with:

```
PINECONE_API_KEY=your_pinecone_key
INDEX_NAME=dense-index
NAMESPACE=global-profiles
API_HOST=0.0.0.0
API_PORT=8000

# For QA endpoint (ChatGPT)
OPENAI_API_KEY=your_openai_key
OPENAI_MODEL=gpt-4o-mini
OPENAI_TEMPERATURE=0.2
OPENAI_MAX_OUTPUT_TOKENS=600
```

2. Create a virtualenv and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Start the API:

```bash
# From the rag-search-service/ folder
uvicorn app.main:app --reload
```

If starting from repo root, either `cd rag-search-service/` or set `PYTHONPATH`:

```bash
PYTHONPATH=$(pwd)/rag-search-service uvicorn app.main:app --reload --app-dir rag-search-service
```

4. Verify:

```bash
curl http://127.0.0.1:8000/api/v1/health | cat
```

## QA (RAG) Endpoint

- Path: `POST /api/v1/qa`
- Request:

```json
{
  "query": "What seniority and skills does user usr-1 have?",
  "top_k": 5,
  "filters": { "visible_events": { "$in": ["event-123"] } },
  "rerank": {
    "model": "bge-reranker-v2-m3",
    "top_n": 5,
    "rank_fields": ["chunk_text"]
  },
  "include_sources": true
}
```

- Response:

```json
{
  "answer": "usr-1 is a senior data engineer with skills in python and airflow [1].",
  "sources": [
    {
      "id": "doc-123",
      "score": 0.93,
      "fields": {
        "chunk_text": "Alice is a senior data engineer with strong Python skills",
        "visible_events": ["event-123"],
        "skills": ["python", "airflow"],
        "seniority": "senior",
        "profession": "data engineer"
      }
    }
  ],
  "query": "What seniority and skills does user usr-1 have?"
}
```

Notes:

- Requires `OPENAI_API_KEY` set in `.env`.
- If no relevant context is found, the API returns a fallback answer: "I don't know based on the available context."

## Seeding data (populate Pinecone)

You can upsert sample or custom data directly via the CLI seeding script.

### Using the provided sample

```bash
python scripts/seed_data.py sample_data/profiles.json --batch-size 100
```

### Using your own data

Supports `.json` (array), `.jsonl` (line-delimited JSON), or `.csv` with headers: `_id, chunk_text, attendee_id, user_id, visible_events, skills, seniority, profession`.

```bash
python scripts/seed_data.py path/to/data.jsonl --format jsonl --batch-size 200 --namespace my-namespace
```

### Through the API (Postman)

Import `CH4-RAG-Search.postman_collection.json` and use:

- `POST /api/v1/upsert` to add records
- `POST /api/v1/search` to retrieve documents
- `POST /api/v1/qa` to get grounded answers with citations
