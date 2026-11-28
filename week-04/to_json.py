
import os
import json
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

print("Counted:", len(records))
print("Cancelled:", cancelled)



by_item = {}
by_date = {}
item_counts = {}

for rec in records:
    item = rec["item_name"]
    date = rec["order_date"]
    amount = rec["amount"]

    by_item[item] = by_item.get(item, 0.0) + amount
    by_date[date] = by_date.get(date, 0.0) + amount

    item_counts[item] = item_counts.get(item, 0) + 1

grand_total = sum(by_item.values())

top_item_name = max(by_item, key=by_item.get)

print("Grand Total:", sales_tools.taka(grand_total))
print("Top Item:", top_item_name)



report = {
    "company": "ThelaGari",
    "week": "2026-10-12 → 2026-10-18",
    "counted": len(records),
    "cancelled": cancelled,
    "grand_total": round(grand_total, 2),

    "top_item": {
        "item_name": top_item_name,
        "orders": item_counts[top_item_name],
        "total_amount": round(by_item[top_item_name], 2)
    },

    "by_item": {
        name: round(amount, 2)
        for name, amount in sorted(by_item.items())
    },

    "by_date": {
        date: round(amount, 2)
        for date, amount in sorted(by_date.items())
    }
}

print("\nJSON Report:")
print(report)



json_file = os.path.join(
    OUTPUT_DIR,
    "report_week2.json"
)

with open(json_file, "w", encoding="utf-8") as fh:
    json.dump(
        report,
        fh,
        ensure_ascii=False,
        indent=2
    )

print("\nJSON লেখা হলো:", json_file)



with open(json_file, "r", encoding="utf-8") as fh:
    loaded_report = json.load(fh)

print("\nJSON Read Test:")

print(type(loaded_report["grand_total"]))
print(loaded_report["top_item"]["item_name"])
print("Grand Total:", sales_tools.taka(loaded_report["grand_total"]))
