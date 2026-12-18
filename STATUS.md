# STATUS

## What was built

A local-first Python CLI (`ffxiv-craft`) that helps FFXIV crafters find
profitable crafts by comparing material costs against sale prices. Built for
Asdale Dynamics, LLC — clear, warm, polished, tested, and local-first.

Files:
- `idea.md` — product idea with VERDICT: BUILD (Step 0)
- `ffxiv_crafting_optimizer/__init__.py` — package marker, version 0.1.0
- `ffxiv_crafting_optimizer/storage.py` — local JSON storage for recipes,
  item prices, and price-prediction endpoints (`~/.ffxiv-crafting-optimizer/{recipes,prices,config}.json`)
- `ffxiv_crafting_optimizer/prices.py` — price resolution: configured
  endpoints first, then locally tracked prices; network failures swallowed so
  the CLI works offline
- `ffxiv_crafting_optimizer/calculator.py` — profit, total cost, margin, and
  profitability per recipe; profitable recipes sorted by profit
- `ffxiv_crafting_optimizer/cli.py` — Typer CLI: add-recipe, list-recipes,
  check, set-price, add-endpoint, list-endpoints, remove-endpoint
- `tests/test_calculator.py`, `tests/test_storage.py`, `tests/test_cli.py`,
  `tests/test_prices.py` — 21 tests, all offline
- `pyproject.toml` — packaging, pytest config, `ffxiv-craft` entry point
- `README.md` — usage with copy-paste commands, credits Asdale Dynamics, LLC
- `LICENSE` — MIT, Copyright (c) 2026 Asdale Dynamics, LLC
- `STATUS.md` — this file

## How to run

```bash
pip install -e .
ffxiv-craft add-recipe "Hallowed Ingot" "Hallowed Ingot" 5000 -m "Dark Matter:3" -m "Wind Shard:12" --craft-cost 100
ffxiv-craft set-price "Dark Matter" 800
ffxiv-craft set-price "Wind Shard" 100
ffxiv-craft check
ffxiv-craft add-endpoint universalis https://api.example.com/price
ffxiv-craft list-endpoints
ffxiv-craft remove-endpoint universalis
```

All data is stored locally in `~/.ffxiv-crafting-optimizer/`. No secrets, API
keys, or personal data are used or stored.

## Verification results

- `python3 -m pytest` — 21 passed, offline, no network
- `pip install --no-index --no-build-isolation -e .` — builds and installs
  offline
- `ffxiv-craft --help` — entry point works
- End-to-end flow verified: Hallowed Ingot (Dark Matter x3 @ 800, Wind Shard
  x12 @ 100, sale 5000, craft cost 100) reports profit 1300 gil at 26.0%
  margin
- Negative input validation verified (negative sale price, craft cost,
  quantity, and tracked price all rejected)
- Test data written to `~/.ffxiv-crafting-optimizer` during verification was
  removed afterwards

## Known gaps

- No price-prediction endpoint is included by default; users add their own via
  `ffxiv-craft add-endpoint`. Unreachable endpoints fail silently and fall
  back to locally tracked prices.
- `check` uses locally tracked prices unless a reachable endpoint supplies
  one; there is no automatic market-board scraping.
- FFXIV item IDs / lodestone data are not integrated; users enter item names
  freely.
