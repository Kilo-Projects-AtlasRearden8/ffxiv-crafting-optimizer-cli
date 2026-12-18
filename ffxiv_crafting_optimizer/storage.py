"""Local JSON storage for recipes, item prices, and price-prediction endpoints."""

import json
import os
from typing import Dict, List, Optional

DEFAULT_DATA_DIR = os.path.join(os.path.expanduser("~"), ".ffxiv-crafting-optimizer")


class DataStore:
    """Persists recipes, tracked item prices, and configured endpoints as JSON."""

    def __init__(self, data_dir: str = DEFAULT_DATA_DIR):
        self.data_dir = data_dir
        os.makedirs(self.data_dir, exist_ok=True)
        self._recipes_path = os.path.join(self.data_dir, "recipes.json")
        self._prices_path = os.path.join(self.data_dir, "prices.json")
        self._config_path = os.path.join(self.data_dir, "config.json")
        self._recipes = self._load(self._recipes_path, {})
        self._prices = self._load(self._prices_path, {})
        self._config = self._load(self._config_path, {"endpoints": []})

    @staticmethod
    def _load(path: str, default):
        try:
            with open(path, "r", encoding="utf-8") as handle:
                data = json.load(handle)
        except (FileNotFoundError, json.JSONDecodeError):
            return default
        return data if data is not None else default

    @staticmethod
    def _save(path: str, data) -> None:
        with open(path, "w", encoding="utf-8") as handle:
            json.dump(data, handle, indent=2)
            handle.write("\n")

    # --- recipes -------------------------------------------------------

    @property
    def recipes(self) -> Dict:
        return self._recipes

    @property
    def prices(self) -> Dict:
        return self._prices

    @property
    def config(self) -> Dict:
        return self._config

    def add_recipe(
        self,
        name: str,
        result: str,
        materials: List[dict],
        sale_price: int,
        craft_cost: int = 0,
    ) -> dict:
        recipe = {
            "name": name,
            "result": result,
            "materials": materials,
            "sale_price": int(sale_price),
            "craft_cost": int(craft_cost),
        }
        self._recipes[name] = recipe
        self._save(self._recipes_path, self._recipes)
        return recipe

    def get_recipe(self, name: str) -> Optional[dict]:
        return self._recipes.get(name)

    def list_recipes(self) -> List[dict]:
        return list(self._recipes.values())

    def delete_recipe(self, name: str) -> Optional[dict]:
        return self._recipes.pop(name, None)

    # --- prices --------------------------------------------------------

    def set_price(self, item: str, price: int) -> int:
        self._prices[item] = int(price)
        self._save(self._prices_path, self._prices)
        return self._prices[item]

    def get_price(self, item: str) -> Optional[int]:
        return self._prices.get(item)

    # --- endpoints -----------------------------------------------------

    def list_endpoints(self) -> List[dict]:
        return list(self._config.get("endpoints", []))

    def add_endpoint(self, name: str, url: str) -> None:
        for endpoint in self._config.setdefault("endpoints", []):
            if endpoint["name"] == name:
                endpoint["url"] = url
                self._save(self._config_path, self._config)
                return
        self._config["endpoints"].append({"name": name, "url": url})
        self._save(self._config_path, self._config)

    def remove_endpoint(self, name: str) -> bool:
        before = len(self._config.get("endpoints", []))
        self._config["endpoints"] = [
            ep for ep in self._config.get("endpoints", []) if ep["name"] != name
        ]
        if len(self._config["endpoints"]) < before:
            self._save(self._config_path, self._config)
            return True
        return False
