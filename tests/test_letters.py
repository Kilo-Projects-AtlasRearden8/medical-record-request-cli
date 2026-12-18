"""Tests for the medical record request letter generator."""

import os

import pytest

from medical_record_request_cli.letters import EDUCATION_DISCLAIMER, render_letter, write_letter
from medical_record_request_cli.models import RecordRequest


@pytest.fixture
def sample_request() -> RecordRequest:
    return RecordRequest.new(
        provider_name="City General Hospital",
        provider_address="100 Main Street, Anytown, IN 46060",
        patient_name="Jane Doe",
        patient_date_of_birth="1980-05-12",
        patient_address="12 Oak Lane, Anytown, IN 46060",
        records_requested=["Cardiology notes", "Lab results"],
        delivery_method="mail",
        request_date="2026-01-05",
    )


def test_render_letter_contains_patient_and_provider(sample_request):
    letter = render_letter(sample_request)
    assert "Jane Doe" in letter
    assert "City General Hospital" in letter
    assert "100 Main Street" in letter
    assert "Cardiology notes" in letter
    assert "Lab results" in letter
    assert "45 CFR 164.524" in letter
    assert "164.524" in letter


def test_render_letter_includes_education_disclaimer(sample_request):
    letter = render_letter(sample_request)
    assert EDUCATION_DISCLAIMER in letter
    assert "NOT MEDICAL OR LEGAL ADVICE" in letter


def test_write_letter_creates_file(tmp_path, sample_request):
    out_dir = os.path.join(str(tmp_path), "letters")
    path = write_letter(sample_request, out_dir)
    assert os.path.exists(path)
    content = open(path, encoding="utf-8").read()
    assert "Jane Doe" in content
    assert "City General Hospital" in content
