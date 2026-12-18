"""Local JSON tracking for medical record requests."""

import json
import os
from datetime import date
from typing import Iterable

from .models import RecordRequest, next_id


def load_requests(path: str) -> list[RecordRequest]:
    """Load tracked requests from a JSON file. Returns [] if the file does not exist."""
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as handle:
        data = json.load(handle)
    return [RecordRequest.from_dict(item) for item in data.get("requests", [])]


def save_requests(path: str, requests: Iterable[RecordRequest]) -> None:
    """Persist tracked requests to a JSON file, creating parent directories as needed."""
    directory = os.path.dirname(os.path.abspath(path))
    if directory and not os.path.exists(directory):
        os.makedirs(directory, exist_ok=True)
    payload = {"requests": [req.to_dict() for req in requests]}
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)


def add_request(path: str, request: RecordRequest) -> RecordRequest:
    """Assign an id, append the request to the tracking file, and save it."""
    requests = load_requests(path)
    request.id = next_id([r.id for r in requests])
    requests.append(request)
    save_requests(path, requests)
    return request


def fulfill_request(path: str, request_id: str, fulfilled_on: str | None = None) -> RecordRequest | None:
    """Mark a request as fulfilled. Returns the updated request, or None if not found."""
    requests = load_requests(path)
    for request in requests:
        if request.id == request_id:
            request.status = "fulfilled"
            request.date_fulfilled = fulfilled_on or date.today().isoformat()
            save_requests(path, requests)
            return request
    return None


def list_requests(path: str) -> list[RecordRequest]:
    """Return all tracked requests."""
    return load_requests(path)


def overdue_requests(path: str) -> list[RecordRequest]:
    """Return pending requests past their HIPAA fulfillment deadline."""
    return [r for r in load_requests(path) if r.is_overdue()]
