
import csv
import logging
import math
from datetime import date
from pathlib import Path


# --------------------------------------------------
# 1. File Paths
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "sales_week3_dirty.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

LOG_FILE = OUTPUT_DIR / "pipeline.log"
REJECTED_FILE = OUTPUT_DIR / "rejected.csv"


# --------------------------------------------------
# 2. Custom Exceptions
# --------------------------------------------------

class BadRecordError(Exception):
    """Parent exception for invalid records."""
    pass


class MissingFieldError(BadRecordError):
    pass


class BadValueError(BadRecordError):
    pass


class DuplicateOrderError(BadRecordError):
    pass


# --------------------------------------------------
# 3. Logging Configuration
# --------------------------------------------------

logger = logging.getLogger("sales_pipeline")
logger.setLevel(logging.DEBUG)
logger.handlers.clear()

formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)

# File handler: DEBUG and above
file_handler = logging.FileHandler(
    LOG_FILE,
    mode="w",
    encoding="utf-8"
)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

# Console handler: WARNING and above
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)


# --------------------------------------------------
# 4. Parse and Validate a Row
# --------------------------------------------------

EXPECTED_PAYMENTS = {
    "bkash",
    "nagad",
    "rocket",
    "card",
    "cash on delivery"
}


def parse_row(row, seen_ids):

    # Check exactly 8 columns
    if len(row) != 8:
        raise MissingFieldError(
            f"Expected 8 columns, found {len(row)}"
        )

    # Clean values
    values = [value.strip() for value in row]

    (
        order_id,
        order_date,
        customer_name,
        item_name,
        quantity,
        amount,
        payment,
        status
    ) = values

    # Required fields
    if not order_id:
        raise MissingFieldError("order_id is empty")

    if not customer_name:
        raise MissingFieldError("customer_name is empty")

    # Duplicate check
    if order_id in seen_ids:
        raise DuplicateOrderError(
            f"Duplicate order_id: {order_id}"
        )

    # Validate date
    try:
        parsed_date = date.fromisoformat(order_date)

        if parsed_date.isoformat() != order_date:
            raise ValueError

    except ValueError:
        raise BadValueError(
            f"Invalid order_date: {order_date}"
        )

    # Validate quantity
    try:
        parsed_quantity = int(quantity)

        if parsed_quantity <= 0:
            raise ValueError

    except ValueError:
        raise BadValueError(
            f"Invalid quantity: {quantity}"
        )

    # Validate amount
    try:
        parsed_amount = float(amount)

        if not math.isfinite(parsed_amount):
            raise ValueError

    except ValueError:
        raise BadValueError(
            f"Invalid amount: {amount}"
        )

    # Validate payment
    payment = payment.lower()

    if payment not in EXPECTED_PAYMENTS:
        raise BadValueError(
            f"Invalid payment method: {payment}"
        )

    # Return validated record
    return {
        "order_id": order_id,
        "order_date": order_date,
        "customer_name": customer_name,
        "item_name": item_name,
        "quantity": parsed_quantity,
        "amount": parsed_amount,
        "payment": payment,
        "status": status.lower()
    }


# --------------------------------------------------
# 5. Process All Rows
# --------------------------------------------------

good_records = []
rejected_records = []
seen_ids = set()

with open(DATA_FILE, "r", encoding="utf-8-sig", newline="") as file:

    reader = csv.reader(file)

    header = next(reader)

    for line_no, row in enumerate(reader, start=2):

        try:
            record = parse_row(row, seen_ids)

        except BadRecordError as error:

            error_type = type(error).__name__

            logger.error(
                "Line %s rejected: %s - %s",
                line_no,
                error_type,
                error
            )

            rejected_records.append({
                "line_no": line_no,
                "error_type": error_type,
                "reason": str(error)
            })

        else:

            seen_ids.add(record["order_id"])
            good_records.append(record)

            logger.debug(
                "Line %s accepted: %s",
                line_no,
                record["order_id"]
            )


# --------------------------------------------------
# 6. Write Rejected Rows
# --------------------------------------------------

with open(
    REJECTED_FILE,
    "w",
    encoding="utf-8",
    newline=""
) as file:

    fieldnames = [
        "line_no",
        "error_type",
        "reason"
    ]

    writer = csv.DictWriter(
        file,
        fieldnames=fieldnames
    )

    writer.writeheader()
    writer.writerows(rejected_records)


# --------------------------------------------------
# 7. Calculate Sales
# --------------------------------------------------

cancelled_records = [
    record for record in good_records
    if record["status"] == "cancelled"
]

sales_records = [
    record for record in good_records
    if record["status"] != "cancelled"
]

sales_amount = sum(
    record["amount"] for record in sales_records
)

total_rows = len(good_records) + len(rejected_records)
good_count = len(good_records)
rejected_count = len(rejected_records)

failure_rate = (
    rejected_count / total_rows * 100
    if total_rows else 0
)


# --------------------------------------------------
# 8. Print Summary
# --------------------------------------------------

print("\n========== SALES PIPELINE REPORT ==========\n")

print(f"Total rows     : {total_rows}")
print(
    f"Good rows      : {good_count} "
    f"(of which cancelled: {len(cancelled_records)})"
)
print(f"Rejected rows  : {rejected_count}")
print(f"Sales amount   : Tk {sales_amount:.2f}")

print(f"Failure rate   : {failure_rate:.1f}% (limit 5%)", end="")

if failure_rate > 5:
    print(" -> ABOVE LIMIT - check before publishing")
    logger.warning(
        "Failure rate %.1f%% is above the 5%% limit",
        failure_rate
    )
else:
    print(" -> WITHIN LIMIT")

print("\nRejected rows saved:", REJECTED_FILE)
print("Pipeline log saved:", LOG_FILE)
