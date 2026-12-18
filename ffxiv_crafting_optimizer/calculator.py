"""Profitability math for FFXIV crafting recipes."""


def compute_profit(recipe: dict, prices: dict) -> dict:
    """Compare a recipe's sale price against its total material cost.

    ``prices`` maps item names to gil prices. Materials without a tracked
    price are reported in ``missing_prices`` and excluded from the cost.
    """
    materials = recipe.get("materials", []) or []
    material_cost = 0
    missing = []
    for material in materials:
        item = material["item"]
        qty = int(material.get("qty", 1))
        price = prices.get(item)
        if price is None:
            missing.append(item)
        else:
            material_cost += int(price) * qty

    sale_price = int(recipe.get("sale_price", 0))
    craft_cost = int(recipe.get("craft_cost", 0))
    total_cost = material_cost + craft_cost
    profit = sale_price - total_cost
    margin = (profit / sale_price * 100) if sale_price else 0.0

    return {
        "recipe": recipe.get("name", "Unknown"),
        "result": recipe.get("result", ""),
        "sale_price": sale_price,
        "material_cost": material_cost,
        "craft_cost": craft_cost,
        "total_cost": total_cost,
        "profit": profit,
        "margin": round(margin, 2),
        "profitable": profit > 0,
        "missing_prices": missing,
    }


def find_profitable(recipes: list, prices: dict) -> list:
    """Return profitable recipes sorted by profit (highest first)."""
    results = [compute_profit(recipe, prices) for recipe in recipes]
    profitable = [result for result in results if result["profitable"]]
    return sorted(profitable, key=lambda item: item["profit"], reverse=True)
