# Data Seeding Guide

## Quick Start

### 1. Using the CLI Script (Recommended)

```bash
# Navigate to the rag-search-service directory
cd rag-search-service

# Install dependencies if you haven't already
pip install -r requirements.txt

# Seed with 20 sample profiles
python scripts/seed_data.py sample_data/profiles_20.json

# Or seed with the smaller dataset
python scripts/seed_data.py sample_data/profiles.json
```

### 2. Using Postman/API

Import the Postman collection and use the `POST /api/v1/upsert` endpoint with the sample data.

### 3. Using Your Own Data

The script supports multiple formats:

```bash
# JSON array
python scripts/seed_data.py your_data.json

# JSONL (line-delimited JSON)
python scripts/seed_data.py your_data.jsonl --format jsonl

# CSV with headers
python scripts/seed_data.py your_data.csv --format csv
```

## Data Format Requirements

### Required Fields

- `id`: Unique identifier for the record
- `chunk_text`: The text content to be embedded and searched

### Optional Fields

- `attendee_id`: Attendee identifier
- `user_id`: User identifier
- `visible_events`: List of event IDs where this profile is visible
- `skills`: List of skills/expertise areas
- `seniority`: Experience level (junior, mid, senior, lead)
- `profession`: Job title or role

## CLI Options

```bash
python scripts/seed_data.py --help

# Options:
# --format: Specify input format (json, jsonl, csv)
# --batch-size: Records per batch (default: 100)
# --namespace: Override default namespace
```

## Sample Data Files

- `sample_data/profiles.json` - 3 basic profiles
- `sample_data/profiles_20.json` - 20 diverse profiles with various roles

## Troubleshooting

### Common Issues

1. **Missing .env file**: Ensure `app/.env` exists with Pinecone credentials
2. **Pinecone connection**: Check your API key and index name
3. **Data format**: Ensure required fields are present and properly formatted

### Validation

The script validates each record before sending to Pinecone:

- Checks required fields exist
- Normalizes data types
- Removes null values

## Batch Processing

For large datasets, the script processes records in batches:

```bash
# Process 50 records at a time
python scripts/seed_data.py large_dataset.json --batch-size 50
```

## Monitoring

The script provides feedback:

- Number of records processed
- Any validation errors
- Success confirmation

## Next Steps

After seeding:

1. Test search functionality: `POST /api/v1/search`
2. Verify data with health check: `GET /api/v1/health`
3. Update metadata as needed: `PUT /api/v1/update-metadata`
