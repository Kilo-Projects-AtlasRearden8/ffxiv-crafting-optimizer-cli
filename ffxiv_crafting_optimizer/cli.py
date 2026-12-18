"""Command-line interface for the FFXIV crafting profitability optimizer."""

import typer

from .calculator import compute_profit, find_profitable
from .prices import PriceFetcher
from .storage import DataStore

app = typer.Typer(
    name="ffxiv-craft",
    help="Local-first CLI that helps FFXIV crafters find profitable crafts "
    "by comparing material costs vs sale prices.",
)


@app.command()
def add_recipe(
    name: str = typer.Argument(..., help="Recipe name, e.g. Hallowed Ingot"),
    result: str = typer.Argument(..., help="Result item name"),
    sale_price: int = typer.Argument(..., help="Expected sale price in gil"),
    material: list[str] = typer.Option(
        [],
        "--material",
        "-m",
        help="Material as ITEM:QTY (repeatable), e.g. -m 'Dark Matter:3'",
    ),
    craft_cost: int = typer.Option(
        0, "--craft-cost", help="Crafting fee or other fixed cost in gil"
    ),
):
    """Add or update a crafting recipe and its expected sale price."""
    if sale_price < 0:
        typer.secho("Sale price cannot be negative.", fg=typer.colors.RED)
        raise typer.Exit(code=1)
    if craft_cost < 0:
        typer.secho("Craft cost cannot be negative.", fg=typer.colors.RED)
        raise typer.Exit(code=1)
    store = DataStore()
    materials = []
    for entry in material:
        if ":" not in entry:
            typer.secho(f"Invalid material '{entry}': use ITEM:QTY", fg=typer.colors.RED)
            raise typer.Exit(code=1)
        item, qty = entry.rsplit(":", 1)
        try:
            qty_int = int(qty)
        except ValueError:
            typer.secho(f"Invalid quantity '{qty}' in '{entry}'", fg=typer.colors.RED)
            raise typer.Exit(code=1)
        if qty_int < 0:
            typer.secho(f"Quantity cannot be negative in '{entry}'", fg=typer.colors.RED)
            raise typer.Exit(code=1)
        materials.append({"item": item.strip(), "qty": qty_int})

    recipe = store.add_recipe(name, result, materials, sale_price, craft_cost)
    typer.secho(f"Added recipe '{recipe['name']}' ({recipe['result']})", fg=typer.colors.GREEN)
    typer.echo(f"  sale price: {recipe['sale_price']} gil")
    typer.echo(f"  craft cost: {recipe['craft_cost']} gil")
    for mat in recipe["materials"]:
        typer.echo(f"  material: {mat['item']} x{mat['qty']}")


@app.command()
def list_recipes():
    """List all tracked recipes."""
    store = DataStore()
    recipes = store.list_recipes()
    if not recipes:
        typer.echo("No recipes tracked yet. Add one with: ffxiv-craft add-recipe ...")
        return
    for recipe in recipes:
        typer.echo(
            f"- {recipe['name']} -> {recipe['result']} "
            f"({recipe['sale_price']} gil, {len(recipe['materials'])} materials)"
        )


@app.command()
def check(
    name: str = typer.Argument(
        None, help="Recipe name to check. Omit to check all tracked recipes."
    )
):
    """Check profitability of recipes using tracked item prices."""
    store = DataStore()
    fetcher = PriceFetcher(store.list_endpoints(), store=store)
    recipes = [store.get_recipe(name)] if name else store.list_recipes()
    if name and recipes[0] is None:
        typer.secho(f"Recipe '{name}' not found.", fg=typer.colors.RED)
        raise typer.Exit(code=1)

    tracked_prices = dict(store.prices)
    prices = dict(tracked_prices)
    for recipe in recipes:
        for material in recipe.get("materials", []) or []:
            item = material["item"]
            if item in prices:
                continue
            fetched = fetcher.fetch(item)
            if fetched is not None:
                prices[item] = fetched

    results = [compute_profit(recipe, prices) for recipe in recipes]
    profitable = [r for r in results if r["profitable"]]
    unprofitable = [r for r in results if not r["profitable"]]

    if profitable:
        typer.secho("Profitable crafts:", fg=typer.colors.GREEN)
        for result in sorted(profitable, key=lambda r: r["profit"], reverse=True):
            missing = (
                f" (missing prices: {', '.join(result['missing_prices'])})"
                if result["missing_prices"]
                else ""
            )
            typer.echo(
                f"  {result['recipe']}: profit {result['profit']} gil "
                f"({result['margin']}% margin){missing}"
            )
    if unprofitable:
        typer.secho("Not profitable:", fg=typer.colors.YELLOW)
        for result in unprofitable:
            typer.echo(
                f"  {result['recipe']}: loss {abs(result['profit'])} gil "
                f"({result['margin']}% margin)"
            )
    if not results:
        typer.echo("No recipes to check.")
        return

    typer.echo(f"\nChecked {len(results)} recipe(s); {len(profitable)} profitable.")


@app.command()
def set_price(
    item: str = typer.Argument(..., help="Item name"),
    price: int = typer.Argument(..., help="Price in gil"),
):
    """Track a manual price for an item (used by profitability checks)."""
    if price < 0:
        typer.secho("Price cannot be negative.", fg=typer.colors.RED)
        raise typer.Exit(code=1)
    store = DataStore()
    store.set_price(item, price)
    typer.secho(f"Tracked {item} at {price} gil", fg=typer.colors.GREEN)


@app.command()
def list_endpoints():
    """List configured price-prediction endpoints."""
    store = DataStore()
    endpoints = store.list_endpoints()
    if not endpoints:
        typer.echo("No endpoints configured.")
        return
    for endpoint in endpoints:
        typer.echo(f"- {endpoint['name']}: {endpoint['url']}")


@app.command()
def add_endpoint(
    name: str = typer.Argument(..., help="Endpoint name"),
    url: str = typer.Argument(..., help="Endpoint base URL"),
):
    """Add or update a configurable price-prediction endpoint."""
    store = DataStore()
    store.add_endpoint(name, url)
    typer.secho(f"Endpoint '{name}' set to {url}", fg=typer.colors.GREEN)


@app.command()
def remove_endpoint(name: str = typer.Argument(..., help="Endpoint name")):
    """Remove a configured price-prediction endpoint."""
    store = DataStore()
    if store.remove_endpoint(name):
        typer.secho(f"Removed endpoint '{name}'", fg=typer.colors.GREEN)
    else:
        typer.secho(f"Endpoint '{name}' not found.", fg=typer.colors.YELLOW)
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()
