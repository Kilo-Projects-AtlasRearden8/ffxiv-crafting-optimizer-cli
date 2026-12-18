"""Tests for the Typer CLI using an isolated data directory."""

from typer.testing import CliRunner

import ffxiv_crafting_optimizer.cli as cli
from ffxiv_crafting_optimizer.storage import DataStore


def _runner_with_tmp(tmp_path, monkeypatch):
    runner = CliRunner()
    monkeypatch.setattr(cli, "DataStore", lambda *a, **k: DataStore(str(tmp_path)))
    return runner


def test_add_recipe(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    result = runner.invoke(
        cli.app,
        [
            "add-recipe",
            "Hallowed Ingot",
            "Hallowed Ingot",
            "5000",
            "-m",
            "Dark Matter:3",
            "-m",
            "Wind Shard:12",
            "--craft-cost",
            "100",
        ],
    )
    assert result.exit_code == 0, result.output
    assert "Hallowed Ingot" in result.output
    assert "5000 gil" in result.output


def test_add_recipe_invalid_material(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    result = runner.invoke(cli.app, ["add-recipe", "X", "X", "100", "-m", "BadMaterial"])
    assert result.exit_code != 0


def test_add_recipe_negative_sale_price(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    result = runner.invoke(cli.app, ["add-recipe", "X", "X", "-5"])
    assert result.exit_code != 0


def test_add_recipe_negative_craft_cost(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    result = runner.invoke(cli.app, ["add-recipe", "X", "X", "100", "--craft-cost", "-5"])
    assert result.exit_code != 0


def test_add_recipe_negative_quantity(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    result = runner.invoke(cli.app, ["add-recipe", "X", "X", "100", "-m", "Ore:-1"])
    assert result.exit_code != 0


def test_set_price_negative(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    result = runner.invoke(cli.app, ["set-price", "Ore", "-10"])
    assert result.exit_code != 0


def test_list_recipes(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    runner.invoke(cli.app, ["add-recipe", "Steel Ingot", "Steel Ingot", "500"])
    result = runner.invoke(cli.app, ["list-recipes"])
    assert result.exit_code == 0
    assert "Steel Ingot" in result.output


def test_check_outputs_profitable_and_unprofitable(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    runner.invoke(
        cli.app, ["add-recipe", "Profitable", "P", "1000", "-m", "Ore:1"]
    )
    runner.invoke(cli.app, ["add-recipe", "Loss", "L", "100", "-m", "Ore:1"])
    runner.invoke(cli.app, ["set-price", "Ore", "100"])
    result = runner.invoke(cli.app, ["check"])
    assert result.exit_code == 0
    assert "Profitable" in result.output
    assert "Loss" in result.output


def test_check_single_recipe(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    runner.invoke(cli.app, ["add-recipe", "Solo", "S", "500", "-m", "Ore:1"])
    runner.invoke(cli.app, ["set-price", "Ore", "100"])
    result = runner.invoke(cli.app, ["check", "Solo"])
    assert result.exit_code == 0
    assert "Solo" in result.output


def test_endpoints(tmp_path, monkeypatch):
    runner = _runner_with_tmp(tmp_path, monkeypatch)
    result = runner.invoke(
        cli.app, ["add-endpoint", "universalis", "https://api.example.com/price"]
    )
    assert result.exit_code == 0
    result = runner.invoke(cli.app, ["list-endpoints"])
    assert result.exit_code == 0
    assert "universalis" in result.output
    assert "https://api.example.com/price" in result.output
    result = runner.invoke(cli.app, ["remove-endpoint", "universalis"])
    assert result.exit_code == 0
