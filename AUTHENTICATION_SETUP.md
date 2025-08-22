# API Token Authentication Setup

## What We've Added

Your FastAPI application now includes API token authentication to secure all endpoints. Here's what was implemented:

### 1. Configuration

- Added `API_TOKEN` field to your settings in `app/config.py`
- The token is loaded from your `.env` file

### 2. Authentication Logic

- Created `app/utils/auth.py` with token validation
- Supports both `Bearer <token>` and direct `<token>` formats
- Gracefully handles missing tokens (allows all requests if no token configured)

### 3. Protected Endpoints

- All API endpoints now require authentication:
  - `GET /api/v1/health`
  - `POST /api/v1/ai/attendees/process`
  - `POST /api/v1/ai/attendees/recommendations`

### 4. Documentation

- Updated README.md with authentication details
- Created `env.example` showing required configuration
- Added `test_auth.py` script for testing

## Quick Setup

1. **Add your API token to `.env`:**

   ```bash
   API_TOKEN=your_secure_token_here
   ```

2. **Restart your FastAPI server:**

   ```bash
   uvicorn app.main:app --reload
   ```

3. **Test authentication:**
   ```bash
   python test_auth.py
   ```

## How It Works

### For Your Team's Database Calls

When your team's database makes API calls, they need to include the token in the `Authorization` header:

```bash
# Option 1: Bearer token (recommended)
curl -H "Authorization: Bearer your_secure_token_here" \
     http://your-api-url/api/v1/health

# Option 2: Direct token
curl -H "Authorization: your_secure_token_here" \
     http://your-api-url/api/v1/health
```

### Security Features

- **Token Validation**: Every request is validated against your configured token
- **Flexible Format**: Accepts both Bearer and direct token formats
- **Graceful Fallback**: If no token is configured, authentication is disabled (useful for development)
- **Clear Error Messages**: Returns proper HTTP status codes (401 for missing auth, 403 for invalid token)

### Production Considerations

- **Use Strong Tokens**: Generate a secure, random token (not a simple word)
- **Environment Variables**: Store the token in your production environment variables
- **HTTPS**: Always use HTTPS in production to protect the token in transit
- **Token Rotation**: Consider rotating tokens periodically for security

## Testing

Run the included test script to verify everything works:

```bash
python test_auth.py
```

This will test both authenticated and unauthenticated requests to show the security in action.
