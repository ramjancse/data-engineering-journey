#!/usr/bin/env python3
"""
Module 6 assignment — starter

Copy this into your own repo and work there:

    cp module-06/assignments/module-06-starter.py week-06/report.py

It runs as-is, but ignores every flag — the ranking is hard-coded to
top 5 items by revenue. Your job is to make the flags real.

Work in this order and run the script after each step:

    Level 1   TODO 1, 2, 3
    Level 2   TODO 4, 5, 6
    Level 3   TODO 7, 8

Needs:  pip install -r module-06/requirements.txt
"""

import argparse
import csv
import logging
import os
import sys
from datetime import date
from dotenv import load_dotenv
import yaml

VERSION = "0.1.0"

# These four are your Layer 1. Leave them here — you will be merging
# config.yaml, the environment and the flags on top of them.
DEFAULTS = {
    "source": "week-06/sales_week3.csv",
    "top": 5,
    "by": "revenue",
    "group": "item",
}

COLUMNS = ["order_id", "order_date", "customer_name", "item_name",
           "quantity", "amount", "payment", "status"]

GROUP_COLUMN = {
    "item": "item_name",
    "customer": "customer_name",
    "payment": "payment",
}

log = logging.getLogger("report")


class BadRecordError(Exception):
    """This row cannot be used."""


def setup_logging(level_name):
    log.setLevel(logging.DEBUG)
    log.handlers.clear()
    to_screen = logging.StreamHandler()
    to_screen.setLevel(getattr(logging, level_name))
    to_screen.setFormatter(logging.Formatter("   %(levelname)-8s %(message)s"))
    log.addHandler(to_screen)


def parse_row(row):
    """Given to you — same validation as Module 5."""
    if len(row) != len(COLUMNS):
        raise BadRecordError(f"expected {len(COLUMNS)} fields, got {len(row)}")

    rec = {}
    for name, value in zip(COLUMNS, row):
        rec[name] = value.strip()

    if not rec["order_id"]:
        raise BadRecordError("order_id is empty")

    try:
        date.fromisoformat(rec["order_date"])
    except ValueError as err:
        raise BadRecordError(f"bad date: {rec['order_date']!r}") from err

    try:
        rec["quantity"] = int(rec["quantity"])
    except ValueError as err:
        raise BadRecordError(
            f"quantity is not a number: {rec['quantity']!r}") from err

    if rec["quantity"] <= 0:
        raise BadRecordError(f"quantity is zero or negative: {rec['quantity']}")

    try:
        rec["amount"] = float(rec["amount"])
    except ValueError as err:
        raise BadRecordError(f"amount is not a number: {rec['amount']!r}") from err

    return rec


# ------------------------------------------------------------------
# TODO 2 — skip the cancelled rows
#
# read_rows currently keeps every row that parses, cancelled included.
# Add an include_cancelled argument. When it is False, skip any row
# whose status is not "delivered" — but still count how many there
# were, so the summary line can report it.
#
# Return (kept, dropped_count, cancelled_count).
# ------------------------------------------------------------------
def read_rows(path, include_cancelled=False):
    with open(path, encoding="utf-8", newline="") as fh:
        rows = list(csv.reader(fh))

    kept = []
    dropped = 0
    cancelled = 0

    for offset, row in enumerate(rows[1:]):
        line_no = offset + 2

        try:
            rec = parse_row(row)
        except BadRecordError as err:
            dropped += 1
            log.error("line %d dropped — %s", line_no, err)
            continue

        if rec["status"].lower() != "delivered":
            if not include_cancelled:
                cancelled += 1
                continue

        kept.append(rec)

    return kept, dropped, cancelled


# ------------------------------------------------------------------
# TODO 3 — make group and by real
#
# Right now this always groups by item_name and always sums amount.
# Use GROUP_COLUMN[group] to pick the column, and sum "amount" for
# revenue or "quantity" for quantity.
#
# Keep the two-key sort. Sorting on the value alone means tied rows
# can swap places between runs, which makes your output impossible
# to diff or test.
# ------------------------------------------------------------------
def rank(records, group, by, top):
    totals = {}

    key_column = GROUP_COLUMN[group]
    value_column = "amount" if by == "revenue" else "quantity"

    for rec in records:
        key = rec[key_column]
        totals[key] = totals.get(key, 0) + rec[value_column]

    pairs = []

    for key in totals:
        value = round(totals[key], 2) if by == "revenue" else totals[key]
        pairs.append((key, value))

    pairs.sort(key=lambda pair: (-pair[1], pair[0]))

    return pairs[:top]


def as_table(pairs, group, by):
    lines = [f"{'rank':>4}  {group:<22}{by:>9}"]
    for index, pair in enumerate(pairs, start=1):
        name, value = pair
        cell = f"{value:>9.2f}" if by == "revenue" else f"{value:>9d}"
        lines.append(f"{index:>4}  {name:<22}{cell}")
    return "\n".join(lines)


# ------------------------------------------------------------------
# TODO 7 — the other two formats
#
# Write as_json(pairs, group, by) and as_csv(pairs, group, by), then
# put all three in a dict so --format can pick one by name:
#
#     RENDER = {"table": as_table, "json": as_json, "csv": as_csv}
#     text = RENDER[args.format](pairs, group, by)
#
# A dict lookup, not an if/elif chain. Adding a fourth format should
# mean adding one function and one dict entry.
# ------------------------------------------------------------------


# ------------------------------------------------------------------
# TODO 4 — mask the key
#
# "sk-demo-0000-not-a-real-key-3f9a"  ->  "sk-demo...3f9a"
# "" or None  ->  "(not set)"
# 11 characters or fewer  ->  all stars
# ------------------------------------------------------------------
def mask(secret):
    if not secret:
        return "(not set)"

    secret = str(secret)

    if len(secret) <= 11:
        return "*" * len(secret)

    return secret[:7] + "..." + secret[-4:]


# ------------------------------------------------------------------
# TODO 5 — load .env and config.yaml
#
# load_env(path):  use dotenv.load_dotenv(path, override=False).
#                  A missing file is fine, not an error.
# load_yaml(path): use yaml.safe_load — NOT yaml.load. Return {} if
#                  the file is missing. Pull out only the keys you
#                  know: source, top, by, group.
# ------------------------------------------------------------------

def load_env(path):
    load_dotenv(path, override=False)


def load_yaml(path):
    if not os.path.exists(path):
        return {}

    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}

    allowed = {"source", "top", "by", "group"}

    return {
        key: value
        for key, value in data.items()
        if key in allowed
    }
# ------------------------------------------------------------------
# TODO 6 — merge the layers, and remember where each value came from
#
# Build (settings, origin) by applying, in this order:
#     DEFAULTS            -> "default"
#     load_yaml(...)      -> "config.yaml"
#     os.environ          -> "env (REPORT_TOP)" etc.
#     the flags, if not None -> "command line"
#
# Then int() the top value, because YAML and the environment give you
# text. Reject top < 1 with a clear message and exit code 2.
# ------------------------------------------------------------------
def resolve_settings(args):
    settings = dict(DEFAULTS)
    origin = {key: "default" for key in DEFAULTS}

    # Load YAML configuration
    yaml_settings = load_yaml(args.config)

    for key, value in yaml_settings.items():
        settings[key] = value
        origin[key] = "config.yaml"

    # Load .env without overwriting existing environment variables
    load_env("week-06/.env")

    env_map = {
        "source": "REPORT_SOURCE",
        "top": "REPORT_TOP",
        "by": "REPORT_BY",
        "group": "REPORT_GROUP",
    }

    for key, env_name in env_map.items():
        if env_name in os.environ:
            settings[key] = os.environ[env_name]
            origin[key] = f"env ({env_name})"

    # Command-line arguments have the highest priority
    for key in ("source", "top", "by", "group"):
        value = getattr(args, key)

        if value is not None:
            settings[key] = value
            origin[key] = "command line"

    try:
        settings["top"] = int(settings["top"])
    except (TypeError, ValueError) as err:
        raise ValueError("top must be a valid integer") from err

    if settings["top"] < 1:
        raise ValueError("top must be at least 1")

    if settings["by"] not in ("revenue", "quantity"):
        raise ValueError("by must be revenue or quantity")

    if settings["group"] not in ("item", "customer", "payment"):
        raise ValueError("group must be item, customer or payment")

    return settings, origin

# ------------------------------------------------------------------
# TODO 1 — the flags
#
# Add to the parser below:
#     --source CSV
#     --top N                 type=int
#     --by                    choices revenue, quantity
#     --group                 choices item, customer, payment
#     --include-cancelled     action="store_true"
#     --format                choices table, json, csv   default "table"
#     --out FILE
#     --config YAML           default "week-06/config.yaml"
#
# Give --source, --top, --by and --group no default at all, so that
# None can mean "the user did not type this".
# ------------------------------------------------------------------
def build_parser():
    parser = argparse.ArgumentParser(
        prog="report.py",
        description="Rank ThelaGari sales by revenue or quantity.",
    )

    parser.add_argument("--source", help="input CSV file")
    parser.add_argument("--top", type=int, help="number of ranked results")
    parser.add_argument("--by", choices=["revenue", "quantity"])
    parser.add_argument("--group", choices=["item", "customer", "payment"])
    parser.add_argument(
        "--include-cancelled",
        action="store_true",
        help="include cancelled orders",
    )
    parser.add_argument(
        "--format",
        choices=["table", "json", "csv"],
        default="table",
    )
    parser.add_argument("--out", help="output file")
    parser.add_argument(
        "--config",
        default="week-06/config.yaml",
        help="configuration YAML file",
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="WARNING",
        help="how much to show on screen",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="ThelaGari report " + VERSION,
    )

    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    setup_logging(args.log_level)

    # After TODO 6 this becomes: settings, origin = resolve_settings(args)
    try:
        settings, origin = resolve_settings(args)
    except ValueError as err:
        print(f"configuration error: {err}", file=sys.stderr)
        return 2
    for key in ("source", "top", "by", "group"):
        log.debug(
            "%s = %s (source: %s)",
            key,
            settings[key],
            origin[key]
        )

    if settings["top"] < 1:
        print("--top must be at least 1", file=sys.stderr)
        return 2

    if not os.path.exists(settings["source"]):
        print("source file not found: " + settings["source"], file=sys.stderr)
        return 2

    records, dropped, cancelled = read_rows(
        settings["source"],
        include_cancelled=args.include_cancelled,
    )

    pairs = rank(
        records,
        settings["group"],
        settings["by"],
        settings["top"],
    )

    text = as_table(pairs, settings["group"], settings["by"])

    total = round(sum(rec["amount"] for rec in records), 2)

    print(text)
    print(f"\n{len(records)} rows counted · {dropped} dropped · "
          f"{cancelled} cancelled · total BDT {total:.2f}")

    # ------------------------------------------------------------------
    # TODO 8 — exit codes
    #
    # 0 = ran, nothing dropped
    # 1 = ran, but rows were dropped
    # 2 = bad settings or bad flags
    #
    # A scheduler reads this number. Returning 0 after a failure means
    # a broken job gets reported as a successful one.
    # ------------------------------------------------------------------
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
