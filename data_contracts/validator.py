"""Contract validation engine supporting CSV and JSONL datasets."""

from __future__ import annotations

import csv
import json
import re
from datetime import date
from pathlib import Path
from typing import Any


def _load_records(data_path: Path) -> tuple[list[str], list[dict[str, Any]]]:
    if data_path.suffix.lower() == ".csv":
        with data_path.open("r", encoding="utf-8", newline="") as fh:
            reader = csv.DictReader(fh)
            return list(reader.fieldnames or []), list(reader)
    if data_path.suffix.lower() == ".jsonl":
        records = [json.loads(line) for line in data_path.read_text(encoding="utf-8").splitlines() if line.strip()]
        headers: list[str] = []
        for rec in records:
            for k in rec.keys():
                if k not in headers:
                    headers.append(k)
        return headers, records
    raise ValueError(f"Unsupported file format: {data_path.suffix}")


def _check_type(value: Any, expected_type: str) -> tuple[bool, Any]:
    s = str(value).strip()
    if expected_type == "string":
        return True, s
    if expected_type == "int":
        try:
            if isinstance(value, bool):
                return False, None
            return True, int(s)
        except ValueError:
            return False, None
    if expected_type == "float":
        try:
            return True, float(s)
        except ValueError:
            return False, None
    if expected_type == "bool":
        if s.lower() in {"true", "false", "1", "0"}:
            return True, s.lower() in {"true", "1"}
        return False, None
    if expected_type == "iso_date":
        try:
            date.fromisoformat(s)
            return True, s
        except ValueError:
            return False, None
    return False, None


def validate_contract(contract_path: Path, data_path: Path) -> dict[str, Any]:
    contract = json.loads(contract_path.read_text(encoding="utf-8"))
    headers, records = _load_records(data_path)
    schema = contract["columns"]
    expected_cols = set(schema.keys())
    incoming_cols = set(headers)

    missing_required = sorted(col for col, spec in schema.items() if col not in incoming_cols and not spec.get("nullable", False))
    missing_optional = sorted(col for col, spec in schema.items() if col not in incoming_cols and spec.get("nullable", False))
    added_cols = sorted(incoming_cols - expected_cols)

    violations: list[dict[str, Any]] = []
    seen_unique: dict[str, set[str]] = {col for col, spec in schema.items() if spec.get("unique")}  # type: ignore[assignment]
    seen_map: dict[str, set[str]] = {col: set() for col in seen_unique}

    for row_num, row in enumerate(records, start=1):
        for col, spec in schema.items():
            if col not in incoming_cols:
                continue
            raw = row.get(col)
            is_blank = raw is None or str(raw).strip() == ""
            if is_blank:
                if not spec.get("nullable", False):
                    violations.append({"row": row_num, "column": col, "rule": "NOT_NULL"})
                continue

            ok, typed_val = _check_type(raw, spec["type"])
            if not ok:
                violations.append({"row": row_num, "column": col, "rule": f"TYPE_{spec['type'].upper()}", "value": raw})
                continue

            if "allowed" in spec and str(typed_val) not in set(map(str, spec["allowed"])):
                violations.append({"row": row_num, "column": col, "rule": "ALLOWED_VALUES", "value": raw})
            if "pattern" in spec and not re.fullmatch(spec["pattern"], str(typed_val)):
                violations.append({"row": row_num, "column": col, "rule": "PATTERN", "value": raw})
            if "min" in spec and typed_val < spec["min"]:
                violations.append({"row": row_num, "column": col, "rule": "MIN_BOUND", "value": raw})
            if col in seen_map:
                key = str(typed_val)
                if key in seen_map[col]:
                    violations.append({"row": row_num, "column": col, "rule": "UNIQUE", "value": raw})
                seen_map[col].add(key)

    breaking = bool(missing_required) or (not contract.get("allow_additional_columns", True) and bool(added_cols))
    passed = (not breaking) and (len(violations) == 0)
    return {
        "contract": contract["name"],
        "version": contract["version"],
        "data_file": data_path.name,
        "rows_checked": len(records),
        "status": "PASS" if passed else "FAIL",
        "breaking_schema_change": breaking,
        "missing_required_columns": missing_required,
        "missing_optional_columns": missing_optional,
        "added_columns": added_cols,
        "violation_count": len(violations),
        "violations": violations,
    }
