"""Tests for local JSON tracking of medical record requests."""

import os

import pytest

from medical_record_request_cli.models import HIPAA_DEADLINE_DAYS, RecordRequest
from medical_record_request_cli.tracking import (
    add_request,
    fulfill_request,
    list_requests,
    load_requests,
    overdue_requests,
    save_requests,
)


@pytest.fixture
def tracking_file(tmp_path):
    return os.path.join(str(tmp_path), "records.json")


def test_add_and_load_round_trip(tracking_file):
    request = RecordRequest.new(
        provider_name="Clinic A",
        provider_address="1 First Ave",
        patient_name="Ada Patient",
        patient_date_of_birth="1970-01-01",
        patient_address="2 Second Ave",
        records_requested=["Visit notes"],
        delivery_method="mail",
    )
    saved = add_request(tracking_file, request)
    assert saved.id == "req_001"
    assert saved.status == "pending"
    assert saved.deadline != ""

    loaded = load_requests(tracking_file)
    assert len(loaded) == 1
    assert loaded[0].id == "req_001"
    assert loaded[0].provider_name == "Clinic A"


def test_add_assigns_incrementing_ids(tracking_file):
    for i in range(3):
        request = RecordRequest.new(
            provider_name=f"Provider {i}",
            provider_address="1 First Ave",
            patient_name="Ada Patient",
            patient_date_of_birth="1970-01-01",
            patient_address="2 Second Ave",
            records_requested=["Notes"],
            delivery_method="mail",
        )
        add_request(tracking_file, request)
    ids = [r.id for r in load_requests(tracking_file)]
    assert ids == ["req_001", "req_002", "req_003"]


def test_fulfill_request(tracking_file):
    request = RecordRequest.new(
        provider_name="Clinic A",
        provider_address="1 First Ave",
        patient_name="Ada Patient",
        patient_date_of_birth="1970-01-01",
        patient_address="2 Second Ave",
        records_requested=["Notes"],
        delivery_method="mail",
    )
    add_request(tracking_file, request)
    updated = fulfill_request(tracking_file, "req_001", "2026-02-01")
    assert updated is not None
    assert updated.status == "fulfilled"
    assert updated.date_fulfilled == "2026-02-01"

    loaded = load_requests(tracking_file)
    assert loaded[0].status == "fulfilled"


def test_fulfill_nonexistent_returns_none(tracking_file):
    assert fulfill_request(tracking_file, "req_999") is None


def test_overdue_detection(tracking_file):
    overdue_req = RecordRequest.new(
        provider_name="Slow Clinic",
        provider_address="1 First Ave",
        patient_name="Ada Patient",
        patient_date_of_birth="1970-01-01",
        patient_address="2 Second Ave",
        records_requested=["Notes"],
        delivery_method="mail",
    )
    overdue_req.deadline = "2020-01-01"
    add_request(tracking_file, overdue_req)

    current_req = RecordRequest.new(
        provider_name="Fast Clinic",
        provider_address="1 First Ave",
        patient_name="Ada Patient",
        patient_date_of_birth="1970-01-01",
        patient_address="2 Second Ave",
        records_requested=["Notes"],
        delivery_method="mail",
    )
    add_request(tracking_file, current_req)

    overdue = overdue_requests(tracking_file)
    assert len(overdue) == 1
    assert overdue[0].provider_name == "Slow Clinic"

    all_requests = list_requests(tracking_file)
    assert len(all_requests) == 2


def test_save_requests_creates_directories(tmp_path):
    path = os.path.join(str(tmp_path), "nested", "dir", "records.json")
    save_requests(path, [])
    assert os.path.exists(path)


def test_hipaa_deadline_is_30_days():
    assert HIPAA_DEADLINE_DAYS == 30
