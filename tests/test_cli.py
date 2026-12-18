"""End-to-end tests for the medical records request CLI."""

import os

import pytest

from medical_record_request_cli.cli import main


def run(args, tmp_path):
    """Run the CLI with --file pointing at a temp tracking file."""
    argv = list(args)
    if "--file" not in argv:
        argv += ["--file", str(tmp_path / "records.json")]
    return main(argv)


def test_init_creates_tracking_file(tmp_path, capsys):
    path = tmp_path / "records.json"
    assert run(["init", "--file", str(path)], tmp_path) == 0
    assert path.exists()
    out = capsys.readouterr().out
    assert f"Initialized tracking file: {path}" in out


def test_init_rejects_existing_file(tmp_path, capsys):
    path = tmp_path / "records.json"
    run(["init", "--file", str(path)], tmp_path)
    assert run(["init", "--file", str(path)], tmp_path) == 1
    out = capsys.readouterr().out
    assert "already exists" in out


def test_add_then_list(tmp_path, capsys):
    path = tmp_path / "records.json"
    run(["init", "--file", str(path)], tmp_path)
    assert (
        run(
            [
                "add",
                "--file",
                str(path),
                "--provider",
                "Clinic A",
                "--address",
                "1 First Ave",
                "--patient",
                "Ada Patient",
                "--dob",
                "1970-01-01",
                "--paddress",
                "2 Second Ave",
                "--records",
                "Visit notes",
                "--delivery",
                "mail",
            ],
            tmp_path,
        )
        == 0
    )
    run(["list", "--file", str(path)], tmp_path)
    out = capsys.readouterr().out
    assert "req_001" in out
    assert "Clinic A" in out
    assert "pending" in out


def test_fulfill_marks_fulfilled(tmp_path, capsys):
    path = tmp_path / "records.json"
    run(["init", "--file", str(path)], tmp_path)
    run(
        [
            "add",
            "--file",
            str(path),
            "--provider",
            "Clinic A",
            "--address",
            "1 First Ave",
            "--patient",
            "Ada Patient",
            "--dob",
            "1970-01-01",
            "--paddress",
            "2 Second Ave",
            "--records",
            "Visit notes",
            "--delivery",
            "mail",
        ],
        tmp_path,
    )
    assert run(["fulfill", "--file", str(path), "--id", "req_001"], tmp_path) == 0
    out = capsys.readouterr().out
    assert "fulfilled" in out


def test_fulfill_unknown_id_fails(tmp_path, capsys):
    path = tmp_path / "records.json"
    run(["init", "--file", str(path)], tmp_path)
    assert run(["fulfill", "--file", str(path), "--id", "req_999"], tmp_path) == 1
    out = capsys.readouterr().out
    assert "not found" in out


def test_list_overdue(tmp_path, capsys):
    path = tmp_path / "records.json"
    run(["init", "--file", str(path)], tmp_path)
    from medical_record_request_cli.tracking import load_requests, save_requests
    from medical_record_request_cli.models import RecordRequest

    req = RecordRequest.new(
        provider_name="Slow Clinic",
        provider_address="1 First Ave",
        patient_name="Ada Patient",
        patient_date_of_birth="1970-01-01",
        patient_address="2 Second Ave",
        records_requested=["Notes"],
        delivery_method="mail",
    )
    req.deadline = "2020-01-01"
    save_requests(str(path), [req])

    run(["list", "--file", str(path), "--overdue"], tmp_path)
    out = capsys.readouterr().out
    assert "Slow Clinic" in out
    assert "OVERDUE" in out


def test_version(tmp_path, capsys):
    assert main(["--version"]) == 0
    out = capsys.readouterr().out
    assert "medical-records" in out


def test_no_command_errors(tmp_path, capsys):
    assert main([]) == 2
    err = capsys.readouterr().err
    assert "required" in err or "usage" in err.lower()
