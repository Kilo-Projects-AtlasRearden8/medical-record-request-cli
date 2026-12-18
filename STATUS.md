# STATUS

## What was built

A local-first Python CLI for drafting HIPAA-style medical records requests and tracking fulfillment (education only, not medical or legal advice), published by Asdale Dynamics, LLC.

Files:
- `idea.md` - quality-gate idea record with VERDICT: BUILD
- `LICENSE` - MIT License, copyright line exactly "Copyright (c) 2026 Asdale Dynamics, LLC"
- `README.md` - overview, Usage section with copy-paste commands, testing instructions, education-only notice, Asdale Dynamics credit
- `pyproject.toml` - project metadata, console script entry point `medical-records`, pytest pythonpath config
- `.gitignore` - caches, build artifacts, runtime data (records.json, letters/)
- `medical_record_request_cli/` - package: `__init__.py`, `__main__.py`, `cli.py`, `letters.py`, `models.py`, `tracking.py`
- `tests/test_letters.py`, `tests/test_tracking.py` - 10 pytest tests
- `STATUS.md` - this file

Features:
- `init` - create a local JSON tracking file
- `draft` - render a printable HIPAA-style request letter (patient, provider, records, 45 CFR 164.524 reference) with an education-only disclaimer; optionally save to a letters folder
- `add` - record a request with an auto-assigned id (req_001, req_002, ...), 30-day HIPAA deadline, pending status
- `list` - list all tracked requests with status and days until deadline; `--overdue` shows only requests past the deadline
- `fulfill` - mark a request fulfilled with a date
- All data stays local in JSON; no accounts, no cloud, no secrets or personal data in files

## How to run

```bash
cd medical-record-request-cli
python3 -m medical_record_request_cli --help

python3 -m medical_record_request_cli init --file records.json
python3 -m medical_record_request_cli draft --provider "Clinic Name" --address "123 Main St" --patient "Jane Doe" --dob 1980-05-12 --paddress "12 Oak Lane" --records "Visit notes; Lab results" --delivery mail --out letters
python3 -m medical_record_request_cli add --file records.json --provider "Clinic Name" --address "123 Main St" --patient "Jane Doe" --dob 1980-05-12 --paddress "12 Oak Lane" --records "Visit notes; Lab results" --delivery mail --letter letters/Clinic_Name_req_001_records_request.txt
python3 -m medical_record_request_cli list --file records.json
python3 -m medical_record_request_cli list --file records.json --overdue
python3 -m medical_record_request_cli fulfill --file records.json --id req_001
```

Without installing: run via `python3 -m medical_record_request_cli` from the project folder. With install (`pip install .`): the `medical-records` console script is available.

## Verification results

- `pytest`: 10 passed (test_letters.py: 3, test_tracking.py: 7)
- Manual smoke test: `init`, `draft`, `add`, `list`, `fulfill`, `--overdue` all worked; letter JSON tracking file written correctly; letter file contains patient name, provider, records, HIPAA citation, and education-only disclaimer
- No .github/workflows files; no stubs, TODOs, or placeholders; no secrets, API keys, or personal data in committed files

## Known gaps

- The `add --letter` path is stored as metadata only; the CLI does not verify the letter file exists.
- `python3 -m medical_record_request_cli` requires running from the source folder unless the package is installed (`pip install .`); in PEP 668-managed Python environments, use a virtual environment for installation.
- Deadlines use the system's local date.
- Education only: confirms provider-specific release processes before sending any real request.
