"""Deterministic fictional Indian ecommerce CSVs; standard library only."""

import argparse
import csv
from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP
import hashlib
import json
import logging
from pathlib import Path
import random

ROOT = Path(__file__).resolve().parents[1]
TABLES = ("categories", "products", "customers", "orders", "order_items")
START = date(2025, 1, 1)
END = date(2026, 12, 1)
CITIES = (
    ("Hyderabad", "Telangana", 22), ("Bengaluru", "Karnataka", 20),
    ("Mumbai", "Maharashtra", 15), ("Delhi", "Delhi", 11),
    ("Chennai", "Tamil Nadu", 9), ("Pune", "Maharashtra", 8),
    ("Kolkata", "West Bengal", 5), ("Ahmedabad", "Gujarat", 4),
    ("Jaipur", "Rajasthan", 3), ("Kochi", "Kerala", 3),
)
# name, price range (INR), baseline demand weight
CATEGORY_SPECS = (
    ("Electronics", 1500, 65000, 14), ("Fashion", 299, 4999, 20),
    ("Home and Kitchen", 199, 11999, 13), ("Beauty", 149, 2499, 11),
    ("Grocery", 79, 1499, 16), ("Books", 149, 1499, 6),
    ("Sports", 299, 8999, 7), ("Toys", 199, 3499, 5),
    ("Stationery", 49, 999, 5), ("Travel Accessories", 399, 7999, 3),
)
SEGMENTS = ("new", "regular", "premium", "business")
STATUSES = ("pending", "confirmed", "shipped", "delivered", "cancelled", "returned")
PAYMENTS = ("upi", "credit_card", "debit_card", "net_banking", "cash_on_delivery", "wallet")
CENT = Decimal("0.01")


def money(value) -> Decimal:
    return Decimal(str(value)).quantize(CENT, rounding=ROUND_HALF_UP)


def timestamp(day: date) -> str:
    return f"{day.isoformat()}T12:00:00+05:30"


def generate_dataset(customers: int = 4000, orders: int = 24000,
                     products: int = 400, seed: int = 42) -> dict[str, list[dict]]:
    """Return repeatable rows; no clock, network, real identities, or global RNG state."""
    if customers < 10 or orders < 2 or products < 10:
        raise ValueError("Use at least 10 customers, 2 orders, and 10 products.")
    rng = random.Random(seed)
    data = {table: [] for table in TABLES}
    for cid, spec in enumerate(CATEGORY_SPECS, 1):
        data["categories"].append(dict(category_id=cid, category_name=spec[0],
            description=f"Synthetic {spec[0].lower()} catalogue for Bharat Bazaar Demo",
            created_at=timestamp(date(2024, 1, 1))))
    by_category = {cid: [] for cid in range(1, 11)}
    for pid in range(1, products + 1):
        cid = (pid - 1) % 10 + 1
        name, low, high, _ = CATEGORY_SPECS[cid - 1]
        price = money(rng.randint(low, high))
        row = dict(product_id=pid, product_name=f"{name} Demo Model {pid:04d}", category_id=cid,
            unit_price=price, cost_price=money(price * Decimal(rng.randint(50, 75)) / 100),
            stock_quantity=rng.randint(0, 500), brand=f"DemoBrand-{(pid % 8) + 1}",
            active=pid % 23 != 0, created_at=timestamp(date(2024, 1, 1)))
        data["products"].append(row)
        by_category[cid].append(row)
    for customer_id in range(1, customers + 1):
        city, state, _ = rng.choices(CITIES, weights=[c[2] for c in CITIES])[0]
        segment = rng.choices(SEGMENTS, weights=[24, 51, 18, 7])[0]
        # Most signups predate the history; some arrive during it. First customer is always eligible.
        signup = date(2024, 1, 1) + timedelta(days=0 if customer_id == 1 else rng.randint(0, 900))
        data["customers"].append(dict(customer_id=customer_id,
            customer_name=f"Synthetic Customer {customer_id:05d}",
            email=f"customer{customer_id:05d}@example.invalid", city=city, state=state,
            customer_segment=segment, signup_date=signup, created_at=timestamp(signup)))
    customer_weights = [dict(new=1, regular=3, premium=5, business=4)[c["customer_segment"]]
                        * (1.2 if c["city"] in ("Hyderabad", "Bengaluru") else 1)
                        for c in data["customers"]]
    dates = [START + timedelta(days=i) for i in range((END - START).days + 1)]
    # Fictional September-November festival uplift, weekend uplift and modest year-two growth.
    date_weights = [(1.9 if d.month in (9, 10, 11) else 0.8 if d.month in (2, 6) else 1.0)
                    * (1.15 if d.weekday() >= 5 else 1) * (1.18 if d.year == 2026 else 1)
                    for d in dates]
    order_dates = sorted([START, END] + rng.choices(dates, weights=date_weights, k=orders - 2))
    for order_id, day in enumerate(order_dates, 1):
        customer = rng.choices(data["customers"], weights=customer_weights)[0]
        while customer["signup_date"] > day:
            customer = rng.choices(data["customers"], weights=customer_weights)[0]
        segment = customer["customer_segment"]
        count = rng.choices([1, 2, 3, 4], weights=[10, 35, 35, 20])[0]
        selected = set()
        subtotal = money(0)
        for _ in range(count):
            weights = [spec[3] for spec in CATEGORY_SPECS]
            if segment in ("premium", "business"):
                weights[0] *= 3
                weights[2] *= 2
            if day.year == 2026:
                weights[8] *= 0.30  # deliberately declining stationery demand
            if day.month in (9, 10, 11):
                weights[0] *= 1.4
                weights[1] *= 1.4
            product = None
            while product is None or product["product_id"] in selected:
                cid = rng.choices(range(1, 11), weights=weights)[0]
                product = rng.choice(by_category[cid])
            selected.add(product["product_id"])
            quantity = rng.randint(2, 4) if segment == "business" else rng.randint(1, 3) if segment == "premium" else rng.choices([1, 2], [85, 15])[0]
            gross = product["unit_price"] * quantity
            discount = money(gross * Decimal(rng.choices([0, 5, 10, 15], [55, 25, 15, 5])[0]) / 100)
            line_total = gross - discount
            subtotal += line_total
            data["order_items"].append(dict(order_item_id=len(data["order_items"]) + 1,
                order_id=order_id, product_id=product["product_id"], quantity=quantity,
                unit_price=product["unit_price"], discount_amount=discount, line_total=line_total))
        order_discount = money(subtotal * Decimal(rng.choices([0, 3, 5], [75, 15, 10])[0]) / 100)
        shipping = money(0 if subtotal - order_discount >= 999 else 49)
        age = (END - day).days
        status = rng.choices(STATUSES, weights=[15, 15, 35, 30, 5, 0] if age < 7 else
                             [2, 3, 8, 80, 5, 2] if age < 30 else [0, 0, 0, 90, 6, 4])[0]
        data["orders"].append(dict(order_id=order_id, customer_id=customer["customer_id"],
            order_date=day, order_status=status,
            payment_method=rng.choices(PAYMENTS, weights=[43, 22, 12, 6, 12, 5])[0],
            discount_amount=order_discount, shipping_amount=shipping,
            total_amount=subtotal + shipping - order_discount, created_at=timestamp(day)))
    validate_dataset(data)
    return data


def validate_dataset(data: dict[str, list[dict]]) -> None:
    """Reject broken references, invalid values, dates, or unreconciled money before writing."""
    ids = {}
    for table in TABLES:
        key = {"categories": "category_id", "products": "product_id", "customers": "customer_id",
               "orders": "order_id", "order_items": "order_item_id"}[table]
        ids[table] = {row[key] for row in data[table]}
        if len(ids[table]) != len(data[table]):
            raise ValueError(f"Duplicate primary key in {table}")
    if len({c["email"] for c in data["customers"]}) != len(data["customers"]):
        raise ValueError("Duplicate email")
    customer_map = {c["customer_id"]: c for c in data["customers"]}
    for customer in data["customers"]:
        if customer["customer_segment"] not in SEGMENTS or (customer["city"], customer["state"]) not in {(c[0], c[1]) for c in CITIES}:
            raise ValueError("Invalid customer segment or city/state")
    for product in data["products"]:
        if product["category_id"] not in ids["categories"] or not 0 <= product["cost_price"] <= product["unit_price"] or product["stock_quantity"] < 0:
            raise ValueError("Invalid product reference or values")
    totals = {oid: money(0) for oid in ids["orders"]}
    item_counts = {oid: 0 for oid in ids["orders"]}
    pairs = set()
    for item in data["order_items"]:
        pair = (item["order_id"], item["product_id"])
        if item["order_id"] not in ids["orders"] or item["product_id"] not in ids["products"] or pair in pairs:
            raise ValueError("Invalid item reference or duplicate order/product")
        pairs.add(pair)
        gross = item["quantity"] * item["unit_price"]
        if item["quantity"] <= 0 or item["unit_price"] < 0 or not 0 <= item["discount_amount"] <= gross or item["line_total"] != gross - item["discount_amount"]:
            raise ValueError("Invalid item quantity or money")
        totals[item["order_id"]] += item["line_total"]
        item_counts[item["order_id"]] += 1
    for order in data["orders"]:
        if order["customer_id"] not in ids["customers"] or order["order_status"] not in STATUSES or order["payment_method"] not in PAYMENTS:
            raise ValueError("Invalid order reference or enum")
        if order["order_date"] < customer_map[order["customer_id"]]["signup_date"]:
            raise ValueError("Order predates signup")
        subtotal = totals[order["order_id"]]
        if not item_counts[order["order_id"]] or not 0 <= order["discount_amount"] <= subtotal or order["shipping_amount"] < 0 or order["total_amount"] != subtotal + order["shipping_amount"] - order["discount_amount"]:
            raise ValueError("Order total does not reconcile")


def write_csvs(data: dict[str, list[dict]], output: Path, seed: int) -> dict:
    """Write CSVs and a manifest with counts, columns, and SHA-256 integrity hashes."""
    validate_dataset(data)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {"generator_version": 1, "seed": seed, "start_date": str(START), "end_date": str(END), "tables": {}}
    for table in TABLES:
        path = output / f"{table}.csv"
        columns = list(data[table][0])
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            writer.writerows(data[table])
        manifest["tables"][table] = {"rows": len(data[table]), "columns": columns,
                                    "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--customers", type=int, default=4000)
    parser.add_argument("--orders", type=int, default=24000)
    parser.add_argument("--products", type=int, default=400)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--output", type=Path, default=ROOT / "data" / "generated")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
    data = generate_dataset(args.customers, args.orders, args.products, args.seed)
    write_csvs(data, args.output, args.seed)
    logging.info("Validated CSVs written to %s: %s", args.output, {t: len(data[t]) for t in TABLES})


if __name__ == "__main__":
    main()
