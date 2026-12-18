# Medical Records Request CLI

A local-first Python CLI that helps you draft printable HIPAA-style medical
records requests and track each request's fulfillment — all on your own
computer, with no accounts and nothing sent to the cloud.

Published by **Asdale Dynamics, LLC** (Indiana, formed October 2026).
Asdale Dynamics makes beginner-friendly AI education, books, guides, and
practical tools. Learn more at https://dylanasdale.github.io

---

## Education only — not medical or legal advice

This tool is published for **educational purposes only**. Asdale Dynamics, LLC
is not a law firm and not a healthcare provider. This tool does not give
medical or legal advice, and it does not guarantee that any provider will
fulfill a request. Every letter it produces includes an education-only
disclaimer. Before sending a request, confirm each provider's current release
process, forms, fees, and address.

---

## Why this exists

Patients have a legal right to see their own medical records under HIPAA
(45 CFR 164.524). In practice, every hospital, clinic, lab, and imaging
center uses different forms, fax numbers, portals, and follow-up steps, so
requests get lost and patients never hear back.

This CLI helps with the paperwork side:

- Draft a printable, provider-specific request letter for each provider.
- Track every request locally: request date, 30-day HIPAA fulfillment
  deadline, and status (pending or fulfilled).
- Spot requests that are past their deadline.

Everything stays on your computer in a local JSON file. No cloud, no signup,
no personal data leaves your machine.

## Installation

You need Python 3.9 or newer.

From the project folder:

```bash
pip install .
```

If your system blocks installing packages (a "externally managed environment"
error), use a virtual environment first:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install .
```

You can also run it directly from the folder without installing:

```bash
python3 -m medical_record_request_cli --help
```

Once installed, the `medical-records` command is available.

## Usage — step by step

### 1. Create a tracking file

```bash
python3 -m medical_record_request_cli init --file records.json
```

This creates an empty local JSON file where your requests will be tracked.

### 2. Draft a request letter

Draft a printable letter for a provider and save it to a `letters/` folder:

```bash
python3 -m medical_record_request_cli draft \
  --provider "City General Hospital" \
  --address "100 Main Street, Anytown, IN 46060" \
  --patient "Jane Doe" \
  --dob 1980-05-12 \
  --paddress "12 Oak Lane, Anytown, IN 46060" \
  --records "Cardiology notes; Lab results; Imaging reports" \
  --delivery mail \
  --out letters
```

The letter prints to your terminal and is saved to
`letters/City_General_Hospital_draft_records_request.txt`. It includes the
patient's name, date of birth, address, the records requested, a HIPAA
reference (45 CFR 164.524), and an education-only disclaimer.

### 3. Track the request

Add the request to your local tracking file so you can follow up on it:

```bash
python3 -m medical_record_request_cli add --file records.json \
  --provider "City General Hospital" \
  --address "100 Main Street, Anytown, IN 46060" \
  --patient "Jane Doe" \
  --dob 1980-05-12 \
  --paddress "12 Oak Lane, Anytown, IN 46060" \
  --records "Cardiology notes; Lab results; Imaging reports" \
  --delivery mail \
  --letter letters/City_General_Hospital_req_001_records_request.txt
```

Each request gets an id like `req_001`, `req_002`, and a 30-day deadline.

### 4. See your requests

List everything you're tracking:

```bash
python3 -m medical_record_request_cli list --file records.json
```

See only requests past their 30-day HIPAA deadline:

```bash
python3 -m medical_record_request_cli list --file records.json --overdue
```

### 5. Mark a request fulfilled

When a provider sends the records:

```bash
python3 -m medical_record_request_cli fulfill --file records.json --id req_001
```

## Example letter output

```
Jane Doe
12 Oak Lane, Anytown, IN 46060

2026-12-18

Medical Records Department
City General Hospital
100 Main Street, Anytown, IN 46060

RE: Request for Medical Records Under HIPAA (45 CFR 164.524)

...

To Whom It May Concern:

I am requesting copies of the following medical records for Jane Doe
(date of birth 1980-05-12): Cardiology notes; Lab results; Imaging reports.

This request is made under the HIPAA Privacy Rule, 45 CFR 164.524, which
gives patients the right to access their protected health information...

Sincerely,

Jane Doe

---
EDUCATION ONLY - NOT MEDICAL OR LEGAL ADVICE. ...
```

## Testing

Run the automated test suite offline:

```bash
pip install pytest
pytest
```

The package includes unit tests for letter generation, local JSON tracking,
and the command-line interface.

## What this is NOT

- Not a substitute for a provider's official release form.
- Not medical advice, legal advice, or a guarantee of fulfillment.
- Not a cloud service — nothing is stored or sent online.

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE.

Credit: Asdale Dynamics, LLC — beginner-friendly AI education, books, guides,
and practical tools (https://dylanasdale.github.io).
