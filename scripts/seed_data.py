import argparse
import csv
import json
import os
from typing import Any, Dict, Iterable, List, Optional

from app.services.pinecone_service import PineconeService


def read_json_array(file_path: str) -> Iterable[Dict[str, Any]]:
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        if not isinstance(data, list):
            raise ValueError("JSON file must contain an array of records")
        for item in data:
            if not isinstance(item, dict):
                raise ValueError("Each JSON array element must be an object")
            yield item


def read_jsonl(file_path: str) -> Iterable[Dict[str, Any]]:
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            if not isinstance(obj, dict):
                raise ValueError("Each JSONL line must be a JSON object")
            yield obj


def parse_list_field(value: Optional[str]) -> Optional[List[str]]:
    if value is None:
        return None
    if isinstance(value, list):
        return value
    text = str(value).strip()
    if not text:
        return None
    try:
        parsed = json.loads(text)
        if isinstance(parsed, list):
            return [str(v) for v in parsed]
    except Exception:
        pass
    if "," in text:
        return [item.strip() for item in text.split(",") if item.strip()]
    return [text]


def read_csv(file_path: str) -> Iterable[Dict[str, Any]]:
    with open(file_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            record: Dict[str, Any] = {
                "id": row.get("id") or row.get("_id"),
                "chunk_text": row.get("chunk_text"),
                "attendee_id": row.get("attendee_id") or None,
                "user_id": row.get("user_id") or None,
                "visible_events": parse_list_field(row.get("visible_events")),
                "skills": parse_list_field(row.get("skills")),
                "seniority": row.get("seniority") or None,
                "profession": row.get("profession") or None,
            }
            yield record


def validate_and_normalize(record: Dict[str, Any]) -> Dict[str, Any]:
    required = ["id", "chunk_text"]
    for field in required:
        if field not in record or record[field] in (None, ""):
            raise ValueError(f"Missing required field: {field}")
    normalized: Dict[str, Any] = {
        "id": str(record["id"]),
        "chunk_text": str(record["chunk_text"]),
    }
    optional_fields = [
        "attendee_id",
        "user_id",
        "visible_events",
        "skills",
        "seniority",
        "profession",
    ]
    for field in optional_fields:
        value = record.get(field)
        if value is not None:
            if field in ("visible_events", "skills") and not isinstance(value, list):
                value = parse_list_field(value)
            normalized[field] = value
    return normalized


def iterate_records(file_path: str, fmt: str) -> Iterable[Dict[str, Any]]:
    fmt_lower = fmt.lower()
    if fmt_lower == "jsonl":
        source = read_jsonl(file_path)
    elif fmt_lower == "json":
        source = read_json_array(file_path)
    elif fmt_lower == "csv":
        source = read_csv(file_path)
    else:
        raise ValueError("Unsupported format. Use one of: json, jsonl, csv")
    for rec in source:
        yield validate_and_normalize(rec)


def detect_format_from_extension(file_path: str) -> str:
    lower = file_path.lower()
    if lower.endswith(".jsonl") or lower.endswith(".ndjson"):
        return "jsonl"
    if lower.endswith(".json"):
        return "json"
    if lower.endswith(".csv"):
        return "csv"
    raise ValueError("Could not detect format from extension. Specify --format explicitly.")


def upsert_in_batches(records: Iterable[Dict[str, Any]], batch_size: int, namespace: Optional[str]) -> int:
    service = PineconeService()
    if namespace:
        service.namespace = namespace
    buffer: List[Dict[str, Any]] = []
    total = 0
    for record in records:
        buffer.append(record)
        if len(buffer) >= batch_size:
            service.upsert_records(buffer)
            total += len(buffer)
            buffer.clear()
    if buffer:
        service.upsert_records(buffer)
        total += len(buffer)
    return total


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed Pinecone index with records.")
    parser.add_argument("data_file", help="Path to input data file (json, jsonl, or csv)")
    parser.add_argument("--format", choices=["json", "jsonl", "csv"], help="Input file format. If omitted, detected from file extension.")
    parser.add_argument("--batch-size", type=int, default=100, help="Number of records per upsert batch")
    parser.add_argument("--namespace", type=str, default=None, help="Override settings namespace for this run")
    args = parser.parse_args()

    file_path = os.path.abspath(args.data_file)
    if not os.path.exists(file_path):
        raise SystemExit(f"File not found: {file_path}")

    fmt = args.format or detect_format_from_extension(file_path)

    records = iterate_records(file_path, fmt)
    total = upsert_in_batches(records, args.batch_size, args.namespace)
    print(f"Upserted {total} records into Pinecone namespace='{args.namespace or 'default-from-settings'}'.")


if __name__ == "__main__":
    main()


