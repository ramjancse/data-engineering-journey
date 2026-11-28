
import os
import csv
import sales_tools

DATA_FILE = "/mnt/d/data-engineering/ostad-de-bootcamp/module-04/data/raw_sales_week2.txt"

OUTPUT_DIR = "week-04/output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

def parse_record(raw):
    parts = raw.split(";")

    return {
        "order_id": sales_tools.clean_id(parts[0]),
        "order_date": parts[1].strip(),
        "customer_name": sales_tools.clean_name(parts[2]),
        "item_name": parts[3].strip(),
        "quantity": int(parts[4].strip()),
        "amount": sales_tools.clean_amount(parts[5]),
        "payment": parts[6].strip().lower(),
        "status": parts[7].strip().lower()
    }

with open(DATA_FILE, "r", encoding="utf-8") as file:
    lines = file.readlines()

records = []
cancelled = 0

for raw in lines:
    rec = parse_record(raw)

    if sales_tools.is_cancelled(rec["status"]):
        cancelled += 1
        continue

    records.append(rec)

print("Total lines:", len(lines))
print("Cancelled:", cancelled)
print("Counted:", len(records))


def totals_by(records, key):
    totals = {}
    counts = {}

    for rec in records:
        name = rec[key]

        totals[name] = totals.get(name, 0.0) + rec["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts


totals, counts = totals_by(records, "item_name")

grand_total = sum(totals.values())

print("\nGrand Total:", sales_tools.taka(grand_total))
print("Unique Products:", len(totals))


COLUMNS = [
    "order_id",
    "order_date",
    "customer_name",
    "item_name",
    "quantity",
    "amount",
    "payment",
    "status"
]

clean_file = os.path.join(
    OUTPUT_DIR,
    "sales_week2_clean.csv"
)

with open(clean_file, "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=COLUMNS)

    writer.writeheader()
    writer.writerows(records)

print(
    f"\nলেখা হলো: {clean_file} "
    f"({len(records)}টা সারি + হেডার)"
)



summary_file = os.path.join(
    OUTPUT_DIR,
    "item_summary.csv"
)

with open(summary_file, "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["item_name", "orders", "total_amount"]
    )

    writer.writeheader()

    for name in sorted(totals):
        writer.writerow({
            "item_name": name,
            "orders": counts[name],
            "total_amount": round(totals[name], 2)
        })

print(
    f"লেখা হলো: {summary_file} "
    f"({len(totals)}টা সারি + হেডার)"
)



back = []

with open(clean_file, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        row["quantity"] = int(row["quantity"])
        row["amount"] = float(row["amount"])

        back.append(row)

csv_total = sum(row["amount"] for row in back)

print(f"\nCSV থেকে ফেরত পড়লাম: {len(back)}টা record")
print("সব মিলিয়ে:", sales_tools.taka(csv_total))
