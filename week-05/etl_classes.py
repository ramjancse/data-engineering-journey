
import csv
import logging
import math
from abc import ABC, abstractmethod
from datetime import date
from pathlib import Path
import json
import time


# --------------------------------------------------
# 1. Paths and Logging
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "sales_week3_dirty.csv"
OUTPUT_DIR = BASE_DIR / "output"

OUTPUT_DIR.mkdir(exist_ok=True)

logger = logging.getLogger("etl_pipeline")
logger.setLevel(logging.DEBUG)
logger.handlers.clear()

formatter = logging.Formatter(
    "%(asctime)s - %(levelname)s - %(message)s"
)

file_handler = logging.FileHandler(
    OUTPUT_DIR / "pipeline.log",
    mode="w",
    encoding="utf-8"
)
file_handler.setLevel(logging.DEBUG)
file_handler.setFormatter(formatter)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)


# --------------------------------------------------
# 2. Custom Exceptions
# --------------------------------------------------

class BadRecordError(Exception):
    pass


class MissingFieldError(BadRecordError):
    pass


class BadValueError(BadRecordError):
    pass


class DuplicateOrderError(BadRecordError):
    pass


# --------------------------------------------------
# 3. Reusable Validation Function
# --------------------------------------------------

EXPECTED_PAYMENTS = {
    "bkash",
    "nagad",
    "rocket",
    "card",
    "cash on delivery"
}


def parse_row(row, seen_ids):

    if len(row) != 8:
        raise MissingFieldError(
            f"Expected 8 columns, found {len(row)}"
        )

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

    if not order_id:
        raise MissingFieldError("order_id is empty")

    if not customer_name:
        raise MissingFieldError("customer_name is empty")

    if order_id in seen_ids:
        raise DuplicateOrderError(
            f"Duplicate order_id: {order_id}"
        )

    try:
        parsed_date = date.fromisoformat(order_date)
        if parsed_date.isoformat() != order_date:
            raise ValueError
    except ValueError:
        raise BadValueError(
            f"Invalid order_date: {order_date}"
        )

    try:
        parsed_quantity = int(quantity)
        if parsed_quantity <= 0:
            raise ValueError
    except ValueError:
        raise BadValueError(
            f"Invalid quantity: {quantity}"
        )

    try:
        parsed_amount = float(amount)
        if not math.isfinite(parsed_amount):
            raise ValueError
    except ValueError:
        raise BadValueError(
            f"Invalid amount: {amount}"
        )

    payment = payment.lower()

    if payment not in EXPECTED_PAYMENTS:
        raise BadValueError(
            f"Invalid payment method: {payment}"
        )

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
# 4. Abstract Classes
# --------------------------------------------------

class Extractor(ABC):

    @abstractmethod
    def extract(self):
        pass


class Transformer(ABC):

    def __init__(self):
        self.rejected = []

    @abstractmethod
    def transform(self, rows):
        pass


class Loader(ABC):

    @abstractmethod
    def load(self, records):
        pass


# --------------------------------------------------
# 5. CSV Extractor
# --------------------------------------------------

class CsvExtractor(Extractor):

    def __init__(self, file_path):
        self.file_path = file_path
        self.rows_read = 0

    def extract(self):

        rows = []

        with open(
            self.file_path,
            "r",
            encoding="utf-8-sig",
            newline=""
        ) as file:

            reader = csv.reader(file)
            next(reader)

            for line_no, row in enumerate(reader, start=2):
                rows.append((line_no, row))

        self.rows_read = len(rows)

        return rows


# --------------------------------------------------
# 6. Week Transformer
# --------------------------------------------------

class WeekTransformer(Transformer):

    def __init__(self):
        super().__init__()
        self.seen_ids = set()

    def transform(self, rows):

        good_records = []

        for line_no, row in rows:

            try:
                record = parse_row(row, self.seen_ids)

            except BadRecordError as error:

                error_type = type(error).__name__

                logger.error(
                    "Line %s rejected: %s - %s",
                    line_no,
                    error_type,
                    error
                )

                self.rejected.append({
                    "line_no": line_no,
                    "error_type": error_type,
                    "reason": str(error)
                })

            else:

                self.seen_ids.add(record["order_id"])
                good_records.append(record)

                logger.debug(
                    "Line %s accepted: %s",
                    line_no,
                    record["order_id"]
                )

        return good_records


# --------------------------------------------------
# 7. Clean CSV Loader
# --------------------------------------------------

class CsvLoader(Loader):

    def __init__(self, file_path):
        self.file_path = file_path

    def load(self, records):

        fieldnames = [
            "order_id",
            "order_date",
            "customer_name",
            "item_name",
            "quantity",
            "amount",
            "payment",
            "status"
        ]

        with open(
            self.file_path,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(records)

        logger.info("Clean CSV saved: %s", self.file_path)


# --------------------------------------------------
# 8. Rejected CSV Loader
# --------------------------------------------------

class RejectLoader(Loader):

    def __init__(self, file_path):
        self.file_path = file_path

    def load(self, records):

        fieldnames = [
            "line_no",
            "error_type",
            "reason"
        ]

        with open(
            self.file_path,
            "w",
            encoding="utf-8",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()
            writer.writerows(records)

        logger.info("Rejected CSV saved: %s", self.file_path)


# --------------------------------------------------
# 9. Pipeline Composition
# --------------------------------------------------

class Pipeline:

    def __init__(
        self,
        extractor,
        transformer,
        loaders,
        reject_loader
    ):
        self.extractor = extractor
        self.transformer = transformer
        self.loaders = loaders
        self.reject_loader = reject_loader

    def run(self):
        rows = self.extractor.extract()
        good_records = self.transformer.transform(rows)
        for loader in self.loaders:
            loader.load(good_records)
        self.reject_loader.load(self.transformer.rejected)
        return good_records


# --------------------------------------------------
# 10. Run Pipeline
# --------------------------------------------------

extractor = CsvExtractor(DATA_FILE)
transformer = WeekTransformer()

clean_loader = CsvLoader(
    OUTPUT_DIR / "orders_week3_clean.csv"
)

reject_loader = RejectLoader(
    OUTPUT_DIR / "rejected.csv"
)

pipeline = Pipeline(
    extractor,
    transformer,
    [clean_loader],
    reject_loader
)

good_records = pipeline.run()

cancelled = [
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

total_rows = extractor.rows_read
good_count = len(good_records)
rejected_count = len(transformer.rejected)

failure_rate = (
    rejected_count / total_rows * 100
    if total_rows else 0
)

print("\n========== ETL PIPELINE REPORT ==========\n")

print(f"Total rows     : {total_rows}")
print(
    f"Good rows      : {good_count} "
    f"(of which cancelled: {len(cancelled)})"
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




# --------------------------------------------------
# 11. Level 3 - Retry Mechanism
# --------------------------------------------------

class TransientError(Exception):
    pass


class FlakyCsvExtractor(CsvExtractor):

    def __init__(self, file_path):
        super().__init__(file_path)
        self.call_count = 0

    def extract(self):

        self.call_count += 1

        if self.call_count <= 2:
            raise TransientError(
                "network drive not available"
            )

        return super().extract()


# --------------------------------------------------
# 12. Retrying Extractor
# --------------------------------------------------

class RetryingExtractor(Extractor):

    def __init__(self, inner):
        self.inner = inner
        self.attempts = 0

    def extract(self):

        for attempt in range(1, 5):

            self.attempts = attempt

            try:
                return self.inner.extract()

            except TransientError as error:

                if attempt == 4:
                    logger.error(
                        "All 4 extraction attempts failed"
                    )
                    raise

                delay = 0.1 * (2 ** (attempt - 1))

                logger.warning(
                    "Attempt %s failed (%s) - retrying in %.1f s",
                    attempt,
                    error,
                    delay
                )

                time.sleep(delay)


# --------------------------------------------------
# 13. JSON Loader
# --------------------------------------------------

class JsonLoader(Loader):

    def __init__(self, file_path):
        self.file_path = file_path

    def load(self, records):

        with open(
            self.file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                records,
                file,
                ensure_ascii=False,
                indent=2
            )

        logger.info(
            "JSON file saved: %s",
            self.file_path
        )


# --------------------------------------------------
# 14. Run Level 3 Pipeline
# --------------------------------------------------

flaky_extractor = FlakyCsvExtractor(DATA_FILE)

retrying_extractor = RetryingExtractor(
    flaky_extractor
)

level3_transformer = WeekTransformer()

level3_pipeline = Pipeline(
    retrying_extractor,
    level3_transformer,
    [
        CsvLoader(OUTPUT_DIR / "orders_week3_clean.csv"),
        JsonLoader(OUTPUT_DIR / "orders_week3_clean.json")
    ],
    RejectLoader(OUTPUT_DIR / "rejected.csv")
)

level3_records = level3_pipeline.run()

print(
    f"\nLevel 3: {flaky_extractor.rows_read} rows read "
    f"after {retrying_extractor.attempts} attempts, "
    f"{len(level3_records)} good rows"
)
