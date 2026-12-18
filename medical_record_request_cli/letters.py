"""Printable HIPAA-style medical records request letters (education only)."""

import os
from datetime import date

from .models import RecordRequest

EDUCATION_DISCLAIMER = (
    "EDUCATION ONLY - NOT MEDICAL OR LEGAL ADVICE. "
    "This letter is a template for educational purposes. "
    "Asdale Dynamics, LLC is not a law firm or healthcare provider. "
    "Confirm each provider's current release process before sending."
)


def render_letter(request: RecordRequest) -> str:
    """Render a printable HIPAA-style request letter for a provider."""
    records = "; ".join(request.records_requested)
    lines = [
        request.patient_name,
        request.patient_address,
        "",
        date.today().isoformat(),
        "",
        "Medical Records Department",
        request.provider_name,
        request.provider_address,
        "",
        "RE: Request for Medical Records Under HIPAA (45 CFR 164.524)",
        "",
        f"Patient Name: {request.patient_name}",
        f"Date of Birth: {request.patient_date_of_birth}",
        f"Patient Address: {request.patient_address}",
        f"Dates of Service: All available records",
        "",
        "To Whom It May Concern:",
        "",
        f"I am requesting copies of the following medical records for {request.patient_name} "
        f"(date of birth {request.patient_date_of_birth}): {records}.",
        "",
        "This request is made under the HIPAA Privacy Rule, 45 CFR 164.524, which gives "
        "patients the right to access their protected health information. Please provide "
        f"the records by {request.delivery_method} to the patient address above.",
        "",
        "If you charge a reasonable, cost-based copy fee, please notify me of the total "
        "before fulfilling this request. If any part of this request is unclear, contact "
        "me at the address above rather than denying the request.",
        "",
        "Thank you for your assistance.",
        "",
        "Sincerely,",
        "",
        request.patient_name,
        "",
        "",
        "---",
        EDUCATION_DISCLAIMER,
        "",
    ]
    return "\n".join(lines)


def write_letter(request: RecordRequest, out_dir: str) -> str:
    """Write the letter to out_dir/<safe-provider>-<id>.txt and return the path."""
    os.makedirs(out_dir, exist_ok=True)
    safe = "".join(c if c.isalnum() or c in ("-", "_") else "_" for c in request.provider_name)
    filename = f"{safe}_{request.id or 'draft'}_records_request.txt"
    path = os.path.join(out_dir, filename)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(render_letter(request))
    return path
