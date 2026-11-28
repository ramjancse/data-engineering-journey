import os
import sales_tools
import csv
DATA_FILE = "/mnt/d/data-engineering/ostad-de-bootcamp/module-04/data/raw_sales_week2.txt"

with open(DATA_FILE, "r", encoding="utf-8") as file:
    lines = file.readlines()
    

print("Total lines:", len(lines))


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

first_record = parse_record(lines[0])

print(first_record)
print(type(first_record))


records = []
cancelled = 0

for raw in lines:
    rec = parse_record(raw)

    if sales_tools.is_cancelled(rec["status"]):
        cancelled += 1
        continue

    records.append(rec)

print("Total records:", len(lines))
print("Cancelled orders:", cancelled)
print("Counted records:", len(records))


def totals_by(records, key):
    totals = {}
    counts = {}

    for rec in records:
        name = rec[key]

        totals[name] = totals.get(name, 0.0) + rec["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts

totals, counts = totals_by(records, "item_name")

print("\nProduct-wise Sales:")

for name in sorted(totals):
    print(name, counts[name], sales_tools.taka(totals[name]))

top_name = ""
top_money = 0.0

for name in totals:
    if totals[name] > top_money:
        top_money = totals[name]
        top_name = name

print("\nTop Selling Product:")
print(
    f"{top_name} — "
    f"{sales_tools.taka(top_money)} "
    f"({counts[top_name]} orders)"
)    

grand_total = sum(totals.values())

print("\nGrand Total:")
print(f"{len(records)} orders — {sales_tools.taka(grand_total)}")


OUTPUT_DIR = "week-04/output"
os.makedirs(OUTPUT_DIR, exist_ok=True)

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

clean_file = os.path.join(OUTPUT_DIR, "sales_week2_clean.csv")

with open(clean_file, "w", encoding="utf-8", newline="") as file:
    writer = csv.DictWriter(file, fieldnames=COLUMNS)

    writer.writeheader()

    for rec in records:
        writer.writerow(rec)

print("CSV created:", clean_file)


summary_file = os.path.join(OUTPUT_DIR, "item_summary.csv")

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

print("Summary CSV created:", summary_file)

back = []

with open(clean_file, "r", encoding="utf-8", newline="") as file:
    reader = csv.DictReader(file)

    for row in reader:
        row["quantity"] = int(row["quantity"])
        row["amount"] = float(row["amount"])

        back.append(row)

print("\nCSV Read Test:")
print("Records read:", len(back))

csv_total = 0.0

for rec in back:
    csv_total += rec["amount"]

print("CSV Total:", sales_tools.taka(csv_total))
print("Original Total:", sales_tools.taka(sum(totals.values())))