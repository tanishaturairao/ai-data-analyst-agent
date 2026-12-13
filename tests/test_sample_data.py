"""Dataset tests run without PostgreSQL and include deliberate data corruption."""

import copy
from decimal import Decimal
import json

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from scripts.generate_sample_data import generate_dataset, validate_dataset, write_csvs
from scripts.load_sample_data import read_manifest


@pytest.fixture(scope="module")
def dataset():
    return generate_dataset(customers=40, orders=80, products=30, seed=42)


def test_generation_is_deterministic(dataset):
    assert dataset == generate_dataset(customers=40, orders=80, products=30, seed=42)
    assert dataset != generate_dataset(customers=40, orders=80, products=30, seed=43)


def test_references_and_money(dataset):
    validate_dataset(dataset)
    assert len(dataset["categories"]) == 10
    assert len(dataset["orders"]) == 80
    assert min(o["order_date"].year for o in dataset["orders"]) == 2025
    assert max(o["order_date"].year for o in dataset["orders"]) == 2026
    products = {p["product_id"] for p in dataset["products"]}
    customers = {c["customer_id"] for c in dataset["customers"]}
    for order in dataset["orders"]:
        assert order["customer_id"] in customers
        items = [i for i in dataset["order_items"] if i["order_id"] == order["order_id"]]
        assert items
        assert sum(i["line_total"] for i in items) + order["shipping_amount"] - order["discount_amount"] == order["total_amount"]
    for item in dataset["order_items"]:
        assert item["product_id"] in products
        assert item["quantity"] > 0
        assert item["line_total"] == item["quantity"] * item["unit_price"] - item["discount_amount"]
        assert all(item[k] >= 0 for k in ("unit_price", "discount_amount", "line_total"))


@pytest.mark.parametrize("table,field,value", [
    ("products", "category_id", -1), ("orders", "customer_id", -1),
    ("order_items", "order_id", -1), ("order_items", "product_id", -1),
    ("order_items", "quantity", 0), ("products", "unit_price", Decimal("-1")),
    ("orders", "total_amount", Decimal("0.01")), ("orders", "order_status", "typo"),
])
def test_invalid_data_is_rejected(dataset, table, field, value):
    damaged = copy.deepcopy(dataset)
    damaged[table][0][field] = value
    with pytest.raises(ValueError):
        validate_dataset(damaged)


def test_duplicate_primary_key_is_rejected(dataset):
    damaged = copy.deepcopy(dataset)
    damaged["customers"].append(damaged["customers"][0])
    with pytest.raises(ValueError, match="Duplicate primary key"):
        validate_dataset(damaged)


def test_csv_manifest_is_repeatable_and_detects_corruption(dataset, tmp_path):
    first = write_csvs(dataset, tmp_path / "first", seed=42)
    second = write_csvs(dataset, tmp_path / "second", seed=42)
    assert first == second
    assert read_manifest(tmp_path / "first") == first
    path = tmp_path / "first/products.csv"
    path.write_text(path.read_text(encoding="utf-8") + "tampered", encoding="utf-8")
    with pytest.raises(ValueError, match="integrity check failed"):
        read_manifest(tmp_path / "first")


@pytest.mark.parametrize("port", [0, 65536])
def test_database_port_validation(port):
    with pytest.raises(ValidationError):
        Settings(_env_file=None, db_port=port)


def test_password_is_redacted():
    settings = Settings(_env_file=None, db_password="test-only-sensitive-value")
    assert "test-only-sensitive-value" not in repr(settings)
    assert "test-only-sensitive-value" not in settings.model_dump_json()


def test_invalid_generator_size():
    with pytest.raises(ValueError):
        generate_dataset(customers=0)
