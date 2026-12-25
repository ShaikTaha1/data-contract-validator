"""CLI for data contract validation."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .validator import validate_contract


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="contract-check", description="Validate CSV/JSONL data against a JSON contract.")
    sub = parser.add_subparsers(dest="command", required=True)
    cmd = sub.add_parser("validate", help="Run contract checks.")
    cmd.add_argument("--contract", type=Path, required=True)
    cmd.add_argument("--data", type=Path, required=True)
    args = parser.parse_args(argv)
    result = validate_contract(args.contract, args.data)
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    sys.exit(main())
