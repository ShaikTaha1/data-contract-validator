# Data Contract Validator

<p align="center"><img src="./assets/contract-gate.svg" alt="Data Contract Validator — Breaking-Change Gate" width="100%" /></p>


[![CI](https://github.com/ShaikTaha1/data-contract-validator/actions/workflows/ci.yml/badge.svg)](https://github.com/ShaikTaha1/data-contract-validator/actions)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat-square&logo=python&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

Zero-dependency declarative **data contract validator** for CSV & JSONL feeds. Enforces schema presence, primitive type coercion (`string`, `int`, `float`, `bool`, `iso_date`), nullability, uniqueness, regex patterns, allowed enums, numeric bounds, and **breaking vs. non-breaking schema evolution checks**—exiting non-zero for CI/CD or Airflow quality gates.

## Validation Flow

```mermaid
flowchart LR
    A["Contract JSON\n(schema + SLA rules)"] --> C["Contract Engine"]
    B["Incoming Batch\n(CSV / JSONL)"] --> C
    C --> D["Breaking Drift\n(removed/missing required cols)"]
    C --> E["Row Violations\n(type, null, enum, regex, unique)"]
    D --> F["PASS / FAIL Gate + Report"]
    E --> F
```

## Quick Start

```bash
python3 -m data_contracts.cli validate --contract sample_data/orders_contract.json --data sample_data/orders_valid.csv
python3 -m data_contracts.cli validate --contract sample_data/orders_contract.json --data sample_data/orders_breaking.csv
python3 -m unittest discover -s tests -v
```

## Production Hygiene (`v1.0.0`)

- [`Dockerfile`](Dockerfile) · [`docs/ADR-001.md`](docs/ADR-001.md) · [`SECURITY.md`](SECURITY.md) · [`CONTRIBUTING.md`](CONTRIBUTING.md)
- Python `3.11` / `3.12` / `3.13` GitHub Actions matrix CI
