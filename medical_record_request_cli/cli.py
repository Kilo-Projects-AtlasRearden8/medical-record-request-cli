"""Command-line interface for drafting and tracking medical records requests."""

import argparse
import os
import sys
from typing import Optional, Sequence

from . import __version__
from .letters import EDUCATION_DISCLAIMER, render_letter, write_letter
from .models import RecordRequest
from .tracking import add_request, fulfill_request, list_requests, load_requests, overdue_requests, save_requests


def _today() -> str:
    from datetime import date

    return date.today().isoformat()


def _print_requests(requests) -> None:
    if not requests:
        print("No requests found.")
        return
    for req in requests:
        overdue = "OVERDUE" if req.is_overdue() else ""
        days = req.days_until_deadline()
        deadline_note = f"{days} day(s) until deadline" if req.status == "pending" else f"fulfilled on {req.date_fulfilled}"
        print(
            f"{req.id} | {req.provider_name} | {req.status} | "
            f"requested {req.request_date} | {deadline_note} {overdue}"
        )


def cmd_init(args: argparse.Namespace) -> int:
    path = args.file
    if os.path.exists(path):
        print(f"Tracking file already exists: {path}")
        return 1
    save_requests(path, [])
    print(f"Initialized tracking file: {path}")
    return 0


def cmd_draft(args: argparse.Namespace) -> int:
    request = RecordRequest.new(
        provider_name=args.provider,
        provider_address=args.address,
        patient_name=args.patient,
        patient_date_of_birth=args.dob,
        patient_address=args.paddress,
        records_requested=[r.strip() for r in args.records.split(";") if r.strip()],
        delivery_method=args.delivery,
        request_date=args.date or _today(),
    )
    letter = render_letter(request)
    print(letter)
    if args.out:
        path = write_letter(request, args.out)
        print(f"\nLetter saved to: {path}", file=sys.stderr)
    print(f"\n{EDUCATION_DISCLAIMER}", file=sys.stderr)
    return 0


def cmd_add(args: argparse.Namespace) -> int:
    request = RecordRequest.new(
        provider_name=args.provider,
        provider_address=args.address,
        patient_name=args.patient,
        patient_date_of_birth=args.dob,
        patient_address=args.paddress,
        records_requested=[r.strip() for r in args.records.split(";") if r.strip()],
        delivery_method=args.delivery,
        request_date=args.date or _today(),
        letter_path=args.letter,
    )
    saved = add_request(args.file, request)
    print(f"Added {saved.id}: {saved.provider_name} ({saved.status})")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    requests = list_requests(args.file)
    if args.overdue:
        requests = overdue_requests(args.file)
        print("Overdue requests (past 30-day HIPAA deadline):")
    else:
        print("Tracked requests:")
    _print_requests(requests)
    return 0


def cmd_fulfill(args: argparse.Namespace) -> int:
    updated = fulfill_request(args.file, args.id, args.date)
    if updated is None:
        print(f"Request not found: {args.id}")
        return 1
    print(f"Marked {args.id} as fulfilled on {updated.date_fulfilled}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="medical-records",
        description="Draft HIPAA-style medical records requests and track fulfillment locally (education only).",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create a new local JSON tracking file")
    p_init.add_argument("--file", default="records.json", help="Path to the tracking JSON file")
    p_init.set_defaults(func=cmd_init)

    p_draft = sub.add_parser("draft", help="Draft and print a HIPAA-style request letter")
    p_draft.add_argument("--provider", required=True, help="Provider or facility name")
    p_draft.add_argument("--address", required=True, help="Provider mailing address")
    p_draft.add_argument("--patient", required=True, help="Patient name")
    p_draft.add_argument("--dob", required=True, help="Patient date of birth (YYYY-MM-DD)")
    p_draft.add_argument("--paddress", required=True, help="Patient mailing address")
    p_draft.add_argument("--records", required=True, help="Records requested, separated by semicolons")
    p_draft.add_argument("--delivery", default="mail", help="Delivery method (default: mail)")
    p_draft.add_argument("--date", help="Request date (YYYY-MM-DD; defaults to today)")
    p_draft.add_argument("--out", help="Directory to save the letter file")
    p_draft.set_defaults(func=cmd_draft)

    p_add = sub.add_parser("add", help="Add a request to the local tracking file")
    p_add.add_argument("--file", default="records.json", help="Path to the tracking JSON file")
    p_add.add_argument("--provider", required=True)
    p_add.add_argument("--address", required=True)
    p_add.add_argument("--patient", required=True)
    p_add.add_argument("--dob", required=True)
    p_add.add_argument("--paddress", required=True)
    p_add.add_argument("--records", required=True)
    p_add.add_argument("--delivery", default="mail")
    p_add.add_argument("--date")
    p_add.add_argument("--letter", help="Path to the saved letter file")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List tracked requests")
    p_list.add_argument("--file", default="records.json")
    p_list.add_argument("--overdue", action="store_true", help="Show only overdue requests")
    p_list.set_defaults(func=cmd_list)

    p_fulfill = sub.add_parser("fulfill", help="Mark a request as fulfilled")
    p_fulfill.add_argument("--file", default="records.json")
    p_fulfill.add_argument("--id", required=True, help="Request id (e.g. req_001)")
    p_fulfill.add_argument("--date", help="Fulfillment date (YYYY-MM-DD; defaults to today)")
    p_fulfill.set_defaults(func=cmd_fulfill)

    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = build_parser()
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return int(exc.code) if exc.code is not None else 0
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
