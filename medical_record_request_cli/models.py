"""Data models for medical record requests."""

from dataclasses import dataclass, field
from datetime import date, timedelta

HIPAA_DEADLINE_DAYS = 30
REQUEST_STATUSES = ("pending", "fulfilled")


def next_id(existing_ids: list[str]) -> str:
    """Return the next request id (req_001, req_002, ...)."""
    existing = {int(i.split("_")[1]) for i in existing_ids if "_" in i}
    number = 1
    while number in existing:
        number += 1
    return f"req_{number:03d}"


@dataclass
class RecordRequest:
    """A single medical records request tracked locally in JSON."""

    id: str
    provider_name: str
    provider_address: str
    patient_name: str
    patient_date_of_birth: str
    patient_address: str
    records_requested: list[str]
    delivery_method: str
    request_date: str
    status: str = "pending"
    deadline: str = ""
    date_fulfilled: str | None = None
    letter_path: str | None = None

    @classmethod
    def new(
        cls,
        provider_name: str,
        provider_address: str,
        patient_name: str,
        patient_date_of_birth: str,
        patient_address: str,
        records_requested: list[str],
        delivery_method: str,
        request_date: str | None = None,
        letter_path: str | None = None,
    ) -> "RecordRequest":
        today = request_date or date.today().isoformat()
        deadline = (date.today() + timedelta(days=HIPAA_DEADLINE_DAYS)).isoformat()
        return cls(
            id="",
            provider_name=provider_name,
            provider_address=provider_address,
            patient_name=patient_name,
            patient_date_of_birth=patient_date_of_birth,
            patient_address=patient_address,
            records_requested=records_requested,
            delivery_method=delivery_method,
            request_date=today,
            status="pending",
            deadline=deadline,
            letter_path=letter_path,
        )

    def is_overdue(self) -> bool:
        """True if the request is still pending past its HIPAA deadline."""
        if self.status != "pending":
            return False
        return date.today() > date.fromisoformat(self.deadline)

    def days_until_deadline(self) -> int:
        """Days remaining until the HIPAA fulfillment deadline (negative if overdue)."""
        return (date.fromisoformat(self.deadline) - date.today()).days

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "provider_name": self.provider_name,
            "provider_address": self.provider_address,
            "patient_name": self.patient_name,
            "patient_date_of_birth": self.patient_date_of_birth,
            "patient_address": self.patient_address,
            "records_requested": self.records_requested,
            "delivery_method": self.delivery_method,
            "request_date": self.request_date,
            "status": self.status,
            "deadline": self.deadline,
            "date_fulfilled": self.date_fulfilled,
            "letter_path": self.letter_path,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "RecordRequest":
        return cls(**data)
