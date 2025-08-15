# RAG Semantic Search Service

## Quickstart

1. Create a `.env` in `rag-search-service/app/.env` with:

```
PINECONE_API_KEY=your_api_key
INDEX_NAME=dense-index
NAMESPACE=global-profiles
API_HOST=0.0.0.0
API_PORT=8000
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the API:

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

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

Import `CH4-RAG-Search.postman_collection.json` and call `POST /api/v1/upsert` with a body like:

```json
{
  "records": [
    {
      "id": "doc-123",
      "chunk_text": "Alice is a senior data engineer with strong Python skills",
      "visible_events": ["event-123"],
      "skills": ["python", "airflow"],
      "seniority": "senior",
      "profession": "data engineer"
    }
  ]
}
```
