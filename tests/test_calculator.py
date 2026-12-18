"""Tests for the profit calculator."""

from ffxiv_crafting_optimizer.calculator import compute_profit, find_profitable


def test_compute_profit_profitable():
    recipe = {
        "name": "Hallowed Ingot",
        "result": "Hallowed Ingot",
        "materials": [{"item": "Dark Matter", "qty": 3}, {"item": "Wind Shard", "qty": 12}],
        "sale_price": 5000,
        "craft_cost": 100,
    }
    prices = {"Dark Matter": 800, "Wind Shard": 100}
    result = compute_profit(recipe, prices)
    assert result["material_cost"] == 3600
    assert result["total_cost"] == 3700
    assert result["profit"] == 1300
    assert result["margin"] == 26.0
    assert result["profitable"] is True
    assert result["missing_prices"] == []


def test_compute_profit_unprofitable():
    recipe = {
        "name": "Mythril Ingot",
        "result": "Mythril Ingot",
        "materials": [{"item": "Mythril Ore", "qty": 4}],
        "sale_price": 1000,
    }
    prices = {"Mythril Ore": 400}
    result = compute_profit(recipe, prices)
    assert result["profit"] == -600
    assert result["profitable"] is False


def test_compute_profit_missing_prices_excluded():
    recipe = {
        "name": "Steel Ingot",
        "result": "Steel Ingot",
        "materials": [{"item": "Iron Ore", "qty": 2}, {"item": "Coal", "qty": 1}],
        "sale_price": 500,
    }
    prices = {"Iron Ore": 100}
    result = compute_profit(recipe, prices)
    assert result["material_cost"] == 200
    assert result["missing_prices"] == ["Coal"]


def test_find_profitable_sorted_by_profit():
    recipes = [
        {
            "name": "Cheap Craft",
            "result": "A",
            "materials": [{"item": "X", "qty": 1}],
            "sale_price": 200,
        },
        {
            "name": "Pricey Craft",
            "result": "B",
            "materials": [{"item": "Y", "qty": 1}],
            "sale_price": 1000,
        },
    ]
    prices = {"X": 50, "Y": 100}
    profitable = find_profitable(recipes, prices)
    names = [item["recipe"] for item in profitable]
    assert names == ["Pricey Craft", "Cheap Craft"]
