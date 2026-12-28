# Module 7 – Experiments

## Experiment 1: The Same City Twice

**My guess:**

If I add the same city twice in `cities.csv`, the matching orders will be duplicated during the left merge. The row count and total revenue will increase.

**Real output:**

- Original rows: 1,106
- Rows after duplicate-city merge: 1,243
- Extra rows: 137
- Original revenue: BDT 737,340.50
- Revenue after duplicate-city merge: BDT 836,657.50
- Revenue increase: BDT 99,317.00

**Why:**

The duplicate Khulna row matched the same 137 Khulna orders again during the merge. This duplicated those orders and increased the total revenue by BDT 99,317.00.

## Experiment 2: Forget One Line

**My guess:**

If I remove the line that fills missing managers with "No manager", the manager revenue table will exclude orders with missing manager values. The total will be lower by BDT 69,714.25.

**Real output:**

- Manager revenue total: BDT 667,626.25
- Missing manager rows: 98
- Revenue excluded: BDT 69,714.25

**Why:**

Without filling missing manager values, pandas `groupby()` excludes rows where the manager is null. As a result, 98 orders were excluded from the manager revenue table, reducing the total by BDT 69,714.25.

## Experiment 3: The Wrong Clock

**My guess:**

If I use UTC instead of Dhaka time, the total revenue will remain the same, but some orders may move to a different month because Dhaka is UTC+6.

**Real output:**

- UTC total revenue: BDT 737,340.50
- Dhaka total revenue: BDT 737,340.50
- Total revenue difference: BDT 0.00
- Example shifted order: `ORD310554`
- UTC timestamp: `2026-11-30 20:38:00`
- Dhaka timestamp: `2026-12-01 02:38:00`
- UTC month: November 2026
- Dhaka month: December 2026

**Why:**

Converting UTC timestamps to Dhaka time adds six hours, so orders near midnight can move into the next calendar month. The overall revenue stays the same because timezone conversion changes timestamps, not order amounts.