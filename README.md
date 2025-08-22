# RAG Semantic Search and AI Attendees Service

## Quickstart

1. Create a `.env` at the project root with:

```
PINECONE_API_KEY=your_pinecone_key
INDEX_NAME=dense-index
NAMESPACE=global-profiles
API_HOST=0.0.0.0
API_PORT=8000

# API Authentication
API_TOKEN=your_secure_api_token_here

# For AI Attendees endpoints (ChatGPT)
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
# From the project root
uvicorn app.main:app --reload
```

4. Verify:

```bash
# Test without authentication (will fail)
curl http://127.0.0.1:8000/api/v1/health | cat

# Test with authentication
curl -H "Authorization: Bearer your_secure_api_token_here" http://127.0.0.1:8000/api/v1/health | cat
```

## AI Attendees Endpoints

### Process Attendee

- Path: `POST /api/v1/ai/attendees/process`
- **Requires**: API token authentication
- Purpose: Submit individual attendee information for AI processing/training. Stores attendee data in vector database for future recommendations.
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
    "answers": [
      {
        "question": "What are your primary career goals?",
        "questionType": "MULTI_SELECT",
        "answerLabel": "Learn new technologies",
        "rank": null,
        "weight": null,
        "textValue": null,
        "numberValue": null,
        "dateValue": null
      },
      {
        "question": "Describe your ideal collaboration style",
        "questionType": "FREE_TEXT",
        "answerLabel": null,
        "rank": null,
        "weight": null,
        "textValue": "I prefer structured communication with clear goals and regular check-ins.",
        "numberValue": null,
        "dateValue": null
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

- All attendee fields (profession, goalsCategory, answers) are combined into a single `chunk_text` for vector storage
- Null fields are excluded from storage
- The `nickname` field is required and should contain realistic names (e.g., "Alice", "Daniel")

### Get Attendee Recommendations

- Path: `POST /api/v1/ai/attendees/recommendations`
- **Requires**: API token authentication
- Purpose: Submit individual attendee information and receive AI-generated recommendations for networking matches with other attendees in the same event.
- Flow:

  1. LLM generates a query from attendee profile
  2. Pinecone searches for top 10 candidates in the same event (excluding the requester)
  3. Reranking selects top 5 candidates
  4. ChatGPT analyzes and selects top 3 candidates with reasoning
  5. Returns up to 3 recommendations with scores and reasoning

- Request: Same as Process Attendee endpoint

- Response:

```json
{
  "eventId": "550e8400-e29b-41d4-a716-446655440000",
  "recommendations": [
    {
      "sourceAttendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "targetAttendeeId": "987fcdeb-51a2-43d1-b567-537725285111",
      "score": 0.9234,
      "reasoning": "• Strong networking potential based on shared technology background\n• Complementary skills in data science that align with your career development goals\n• Both interested in structured collaboration approaches"
    },
    {
      "sourceAttendeeId": "123e4567-e89b-12d3-a456-426614174000",
      "targetAttendeeId": "456defab-78c9-12e3-f456-648836396222",
      "score": 0.8912,
      "reasoning": "• Mutual interest in career development and learning new technologies\n• Compatible communication preferences for collaboration\n• Professional background that could lead to valuable knowledge sharing"
    }
  ]
}
```

Notes:

- **Hardcoded parameters**: Always uses `top_k=10` and reranks to top 5, then ChatGPT selects top 3
- **Dynamic candidate selection**: If reranking returns fewer than 3 candidates, ChatGPT will return that number
- **Double protection against self-recommendation**:
  1. Pinecone filter excludes the requesting attendee
  2. Application-level validation ensures no self-recommendations
- **Performance diagnostics**: Console output shows timing breakdown for each operation
- Requires `OPENAI_API_KEY` set in `.env`

## API Authentication

All API endpoints require authentication using an API token. The token should be included in the `Authorization` header of your requests.

### Authentication Methods

1. **Bearer Token (Recommended)**:

   ```
   Authorization: Bearer your_secure_api_token_here
   ```

2. **Direct Token**:
   ```
   Authorization: your_secure_api_token_here
   ```

### Setting Up Authentication

1. Add your API token to your `.env` file:

   ```
   API_TOKEN=your_secure_api_token_here
   ```

2. Include the token in all API requests:
   ```bash
   curl -H "Authorization: Bearer your_secure_api_token_here" \
        http://127.0.0.1:8000/api/v1/health
   ```

**Note**: If no `API_TOKEN` is set in your environment, authentication will be disabled (allowing all requests). This is useful for development but should not be used in production.

## Health Check

- Path: `GET /api/v1/health`
- Purpose: Health check endpoint to verify service status and Pinecone connection
- **Requires**: API token authentication
- Response:

```json
{
  "status": "healthy",
  "index_name": "dense-index",
  "namespace": "global-profiles"
}
```

## Environment Variables

| Variable                   | Description                     | Required | Default       |
| -------------------------- | ------------------------------- | -------- | ------------- |
| `PINECONE_API_KEY`         | Your Pinecone API key           | Yes      | -             |
| `INDEX_NAME`               | Pinecone index name             | Yes      | -             |
| `NAMESPACE`                | Pinecone namespace              | Yes      | -             |
| `API_HOST`                 | API host binding                | No       | `0.0.0.0`     |
| `API_PORT`                 | API port                        | No       | `8000`        |
| `API_TOKEN`                | API token for authentication    | No       | -             |
| `OPENAI_API_KEY`           | OpenAI API key for AI endpoints | Yes      | -             |
| `OPENAI_MODEL`             | OpenAI model to use             | No       | `gpt-4o-mini` |
| `OPENAI_TEMPERATURE`       | OpenAI temperature setting      | No       | `0.2`         |
| `OPENAI_MAX_OUTPUT_TOKENS` | OpenAI max output tokens        | No       | `600`         |

## Development

### Project Structure

```
CH4-RAG-BE/
├── app/
│   ├── models/          # Pydantic models for requests/responses
│   ├── routers/         # FastAPI route definitions
│   ├── services/        # Business logic and external service integrations
│   └── utils/           # Utility functions and exceptions
├── dummy-data/          # Sample data for testing
├── scripts/             # Utility scripts
└── requirements.txt     # Python dependencies
```

### Running Tests

```bash
# Start the service
uvicorn app.main:app --reload

# Test the health endpoint (will fail without auth)
curl http://127.0.0.1:8000/api/v1/health

# Test with authentication
curl -H "Authorization: Bearer your_secure_api_token_here" \
     http://127.0.0.1:8000/api/v1/health

# Test with sample data
python scripts/populate_attendees.py
```

### Docker

```bash
# Build the image
docker build -t rag-search-service .

# Run the container
docker run -p 8000:8000 --env-file .env rag-search-service
```

## API Contract

The service implements a simplified API focused on AI-powered attendee networking recommendations:

1. **Process Attendee** (`POST /api/v1/ai/attendees/process`): Ingests attendee data and stores it in the vector database
2. **Get Recommendations** (`POST /api/v1/ai/attendees/recommendations`): Generates personalized networking recommendations using LLM-RAG-LLM flow
3. **Health Check** (`GET /api/v1/health`): Service health and status information

All other endpoints have been removed to focus on the core AI attendees functionality.
