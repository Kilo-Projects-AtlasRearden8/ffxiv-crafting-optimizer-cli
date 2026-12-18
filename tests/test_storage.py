"""Tests for local JSON storage."""

import os

from ffxiv_crafting_optimizer.storage import DataStore


def test_add_and_list_recipe(tmp_path):
    store = DataStore(str(tmp_path))
    recipe = store.add_recipe(
        "Hallowed Ingot",
        "Hallowed Ingot",
        [{"item": "Dark Matter", "qty": 3}],
        5000,
        craft_cost=100,
    )
    assert recipe["name"] == "Hallowed Ingot"
    assert recipe["sale_price"] == 5000
    assert recipe["craft_cost"] == 100
    assert len(store.list_recipes()) == 1
    assert store.get_recipe("Hallowed Ingot")["materials"][0]["item"] == "Dark Matter"


def test_recipe_persistence_across_instances(tmp_path):
    store = DataStore(str(tmp_path))
    store.add_recipe("Steel Ingot", "Steel Ingot", [{"item": "Iron Ore", "qty": 2}], 500)

    reloaded = DataStore(str(tmp_path))
    assert reloaded.get_recipe("Steel Ingot")["sale_price"] == 500


def test_delete_recipe(tmp_path):
    store = DataStore(str(tmp_path))
    store.add_recipe("A", "A", [], 100)
    store.add_recipe("B", "B", [], 200)
    assert store.delete_recipe("A")["name"] == "A"
    assert store.get_recipe("A") is None
    assert len(store.list_recipes()) == 1


def test_price_roundtrip_and_persistence(tmp_path):
    store = DataStore(str(tmp_path))
    store.set_price("Dark Matter", 800)
    assert store.get_price("Dark Matter") == 800

    reloaded = DataStore(str(tmp_path))
    assert reloaded.get_price("Dark Matter") == 800


def test_endpoints_add_list_remove(tmp_path):
    store = DataStore(str(tmp_path))
    store.add_endpoint("universalis", "https://api.example.com/universalis")
    endpoints = store.list_endpoints()
    assert len(endpoints) == 1
    assert endpoints[0]["name"] == "universalis"
    assert endpoints[0]["url"] == "https://api.example.com/universalis"

    store.add_endpoint("universalis", "https://api.example.com/new")
    assert store.list_endpoints()[0]["url"] == "https://api.example.com/new"

    assert store.remove_endpoint("universalis") is True
    assert store.list_endpoints() == []
    assert store.remove_endpoint("missing") is False

    reloaded = DataStore(str(tmp_path))
    assert reloaded.list_endpoints() == []
