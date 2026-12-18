"""Allow running the package as: python -m medical_record_request_cli"""

import sys

from .cli import main

if __name__ == "__main__":
    sys.exit(main())
