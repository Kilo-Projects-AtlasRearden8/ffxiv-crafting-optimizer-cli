# FFXIV Crafting Profitability Optimizer

A friendly, local-first command-line tool that helps FFXIV crafters find
profitable crafts by comparing material costs against sale prices. Track your
recipes, record item prices in gil, and run a single command to see what's
worth making before you spend your materials. Everything stays on your
computer in local JSON files — nothing is sent anywhere unless you choose to
add a price-prediction endpoint.

Built by **Asdale Dynamics, LLC** (Indiana), practical tools for crafters,
authors, and small businesses. Licensed under the MIT License.

## The problem

FFXIV crafters who sell on the market board usually check prices by hand:
opening universalis.app and XIVAPI in browser tabs, copying numbers into a spreadsheet, and
doing mental math for every recipe. It is slow, it is error-prone, and most
potential profits are never checked at all because each recipe takes minutes
to evaluate. Crafters only discover they crafted at a loss after the gil and
time are already spent.

This tool removes the manual lookup. You track a recipe's materials and
expected sale price once, record item prices as you see them, and run one
command to see which crafts are profitable before you commit your materials.

## Features

- Track crafting recipes with materials, quantities, sale price, and fixed
  crafting cost
- Record and look up item prices in gil
- Run profitability checks: profit, loss, and margin per recipe
- Works offline — all data lives in local JSON files under
  `~/.ffxiv-crafting-optimizer`
- Configurable price-prediction endpoints for optional price lookups
- No secrets, no API keys, no account required

## Installation

From the project folder:

```bash
pip install -e .
```

This installs the `ffxiv-craft` command on your PATH.

## Usage

### Add a recipe

```bash
ffxiv-craft add-recipe "Hallowed Ingot" "Hallowed Ingot" 5000 -m "Dark Matter:3" -m "Wind Shard:12" --craft-cost 100
```

Arguments:
- Recipe name
- Result item name
- Expected sale price in gil

Options:
- `-m ITEM:QTY` — a material and quantity (repeatable), e.g.
  `-m "Dark Matter:3"`
- `--craft-cost N` — fixed crafting fee in gil (default 0)

### Track an item price

```bash
ffxiv-craft set-price "Dark Matter" 800
ffxiv-craft set-price "Wind Shard" 100
```

### List tracked recipes

```bash
ffxiv-craft list-recipes
```

### Check profitability

Check every tracked recipe:

```bash
ffxiv-craft check
```

Check one recipe:

```bash
ffxiv-craft check "Hallowed Ingot"
```

The command prints profitable crafts first (profit and margin), then
unprofitable ones, and flags any materials that still lack a tracked price.

### Configure price-prediction endpoints

Endpoints are optional. When configured, `ffxiv-craft check` queries them
for item prices before falling back to your locally tracked prices. If an
endpoint cannot be reached, it is skipped and the CLI keeps working offline.

```bash
ffxiv-craft add-endpoint universalis https://api.example.com/price
ffxiv-craft list-endpoints
ffxiv-craft remove-endpoint universalis
```

## Data

All data is stored locally as JSON files in `~/.ffxiv-crafting-optimizer/`:
- `recipes.json` — your tracked recipes
- `prices.json` — item prices you have recorded
- `config.json` — configured price-prediction endpoints

No data leaves your machine unless you add and query an external endpoint.

## Tests

Run the test suite offline with pytest:

```bash
pytest
```

or

```bash
python3 -m pytest
```

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC. See LICENSE for details.

## About

Asdale Dynamics, LLC (Indiana, formed October 2026) is founded by Dylan
Asdale, a registered nurse turned AI author. The LLC publishes
beginner-friendly AI education, practical open-source tools, and small-business
helpers. This FFXIV crafting tool is one of those practical tools: clear,
warm, polished, tested, and local-first.
