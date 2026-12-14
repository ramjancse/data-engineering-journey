# Module 6 – Config-Driven Sales Reporting CLI

## Overview

A Python CLI tool that reads sales CSV data, validates records, and generates sales reports grouped by item, customer, or payment method.

## Features

- CSV data validation and error handling.
- Revenue and quantity-based ranking.
- Grouping by item, customer, and payment method.
- Exclude cancelled orders by default.
- Include cancelled orders using `--include-cancelled`.
- Configuration using YAML and environment variables.
- CLI arguments override other configuration settings.
- DEBUG logging shows the source of each setting.
- API key masking using `mask()`.

## Configuration

Configuration precedence:

1. Default values
2. `config.yaml`
3. Environment variables (`.env`)
4. Command-line arguments

## Run the Report

```bash
python3 week-06/report.py
```

Show the top 2 items:

```bash
python3 week-06/report.py --top 2
```

Rank by quantity:

```bash
python3 week-06/report.py --by quantity --top 3
```

Group by payment method:

```bash
python3 week-06/report.py --group payment
```

Enable DEBUG logging:

```bash
python3 week-06/report.py --log-level DEBUG --top 2
```

## Configuration Precedence Tests

```bash
python3 week-06/report.py --top 2
```

```bash
REPORT_TOP=3 python3 week-06/report.py
```

```bash
REPORT_TOP=3 python3 week-06/report.py --top 2
```

## Dependencies

Install dependencies:

```bash
pip install -r requirements.txt
```

Pinned dependencies:

- PyYAML 6.0.2
- python-dotenv 1.0.1

Fresh virtual environment test:

```bash
python3 -m venv .venv-test
source .venv-test/bin/activate
pip install -r requirements.txt
python3 -c "import yaml, dotenv; print('Both imports successful')"
deactivate
rm -rf .venv-test
```

## Security

- `.env` is excluded from Git.
- `.env.example` provides a sample environment configuration.
- API keys are masked before displaying.

## Expected Default Report

- 17 rows counted
- 6 invalid rows dropped
- 1 cancelled order excluded
- Total revenue: BDT 14030.75

## Submission Files

- `report.py`
- `config.yaml`
- `.env.example`
- `README.md`
- Root `requirements.txt`
