"""Generate synthetic e-commerce sales data for the dashboard demo."""
import random
import csv
from datetime import date, timedelta

CATEGORIES = {
    "Electronics": (50, 500),
    "Clothing": (15, 120),
    "Home & Garden": (20, 200),
    "Sports": (25, 150),
    "Books": (8, 40),
}
REGIONS = ["North", "South", "East", "West"]

random.seed(42)

start = date(2023, 1, 1)
end = date(2024, 12, 31)
days = (end - start).days + 1

rows = []
order_num = 1
for day_offset in range(days):
    current_date = start + timedelta(days=day_offset)
    # 2–6 orders per day
    for _ in range(random.randint(2, 6)):
        category = random.choice(list(CATEGORIES.keys()))
        price_low, price_high = CATEGORIES[category]
        unit_price = round(random.uniform(price_low, price_high), 2)
        units_sold = random.randint(1, 20)
        revenue = round(unit_price * units_sold, 2)
        rows.append({
            "date": current_date.isoformat(),
            "order_id": f"ORD-{order_num:05d}",
            "category": category,
            "region": random.choice(REGIONS),
            "units_sold": units_sold,
            "unit_price": unit_price,
            "revenue": revenue,
        })
        order_num += 1

output_path = "data/sales_data.csv"
with open(output_path, "w", newline="") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Generated {len(rows)} rows → {output_path}")
