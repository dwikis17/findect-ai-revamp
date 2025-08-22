# RAG Semantic Search and QA Service

## Quickstart

1. Create a `.env` at the project root with:

```
PINECONE_API_KEY=your_pinecone_key
INDEX_NAME=dense-index
NAMESPACE=global-profiles
API_HOST=0.0.0.0
API_PORT=8000

# For QA endpoint (ChatGPT)
OPENAI_API_KEY=your_openai_key // optional
OPENAI_MODEL=gpt-4o-mini //optional
OPENAI_TEMPERATURE=0.2 //optional
OPENAI_MAX_OUTPUT_TOKENS=600 //optional
```

2. Create a virtualenv and install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Start the API:

```bash
# From the project root
uvicorn app.main:app --reload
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

## Recommend Endpoint (Profile → Query → Top3 Reasons)

- Path: `POST /api/v1/recommend`
- Flow: LLM builds a concise query from the provided `profile` and `motivations` → Pinecone retrieves top_k (default 10) and reranks to top N (default 3) → LLM writes tailored reasons for each top candidate.
- Request:

```json
{
  "profile": {
    "role": "founder",
    "industry": "climate tech",
    "location": "SF"
  },
  "motivations": {
    "goal": "meet senior data scientists interested in climate"
  },
  "top_k": 10,
  "rerank_top_n": 3
}
```

- Response:

```json
{
  "query": "senior data scientists interested in climate",
  "candidates": [
    {
      "id": "doc-123",
      "score": 0.94,
      "reasoning": "- Works on climate modeling with Python\n- Senior experience aligns with founder needs",
      "fields": { "chunk_text": "..." }
    },
    {
      "id": "doc-456",
      "score": 0.92,
      "reasoning": "- Published research in sustainability\n- Active in Bay Area climate community",
      "fields": { "chunk_text": "..." }
    },
    {
      "id": "doc-789",
      "score": 0.91,
      "reasoning": "- Leads data science team in clean energy\n- Mentors founders on data hiring",
      "fields": { "chunk_text": "..." }
    }
  ]
}
```

Notes:

- Requires `OPENAI_API_KEY` set in `.env`.
- You can tune retrieval size via `top_k` and rerank size via `rerank_top_n`.

## AI Attendees Endpoints

### Process Attendee Data

- Path: `POST /api/v1/ai/attendees/process`
- Purpose: Submit individual attendee information for AI processing and store in vector database
- Request:

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "attendee": {
    "attendeeId": "123e4567-e89b-12d3-a456-426614174000",
    "nickname": "Alice Johnson",
    "profession": {
      "name": "Software Engineer",
      "categoryName": "Technology"
    },
    "goalsCategory": {
      "name": "Career Development"
    },
    "answers": [
      {
        "question": "What are your primary career goals?",
        "questionType": "MULTI_SELECT",
        "answerLabel": "Learn new technologies"
      },
      {
        "question": "Describe your ideal collaboration style",
        "questionType": "FREE_TEXT",
        "textValue": "I prefer structured communication with clear goals and regular check-ins."
      }
    ]
  }
}
```

- Response:

```json
{
  "message": "Attendee data processed successfully",
  "status": "success"
}
```

Notes:

- Null fields are automatically excluded from the vector store
- `eventId` and `attendeeId` are stored as metadata
- All other fields are combined into `chunk_text` for semantic search

### Get Attendee Recommendations

- Path: `POST /api/v1/ai/attendees/recommendations`
- Purpose: Generate networking recommendations for an attendee based on their profile and other attendees in the same event
- Flow: LLM builds query from attendee profile → RAG retrieves top 10 and reranks to top 5 (or fewer if less available) → LLM selects top candidates (up to 3) and explains networking potential for each match
- Request:

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "attendee": {
    "attendeeId": "123e4567-e89b-12d3-a456-426614174000",
    "nickname": "Alice",
    "profession": {
      "name": "Software Engineer",
      "categoryName": "Technology"
    },
    "goalsCategory": {
      "name": "Career Development"
    },
    "answers": [...]
  },

}
```

- Response:

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "recommendations": [
    {
      "sourceAttendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "targetAttendeeId": "234e5678-e89b-12d3-a456-426614174011",
      "score": 0.845,
      "reasoning": "Both attendees work in technology roles and show complementary skills. Alice's software engineering background pairs well with Bob's UX design expertise."
    }
  ]
}
```

Notes:

- Requires `OPENAI_API_KEY` set in `.env`
- **Double protection against self-recommendation**: Pinecone filter + code validation ensures users never get recommended to themselves
- Filters by `eventId` to only recommend within the same event
- Always retrieves top 10 candidates and reranks to top 5 (or fewer if less available)
- LLM intelligently selects the top candidates (up to 3) and generates reasoning for each
- Scores are rounded to 4 decimal places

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
- `POST /api/v1/recommend` to get top 3 candidates with tailored reasons
- `POST /api/v1/ai/attendees/process` to store attendee data for AI processing
- `POST /api/v1/ai/attendees/recommendations` to get networking recommendations
