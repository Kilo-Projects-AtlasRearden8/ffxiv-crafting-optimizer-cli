Problem: FFXIV crafters check material costs vs sale prices by hand across browser tabs and spreadsheets, so they miss profitable crafts and sometimes craft at a loss. Example: a crafter wants to sell "Hallowed Ingot" on the market board but doesn't realize its three component materials cost more in total than the ingot's sale price on their home server — they only discover the loss after spending gil and crafting time.

Who: FFXIV players who craft gear, consumables, and materials to sell for gil, especially casual crafters and small-scale resellers who check prices manually before each crafting session.

Today: They cope by opening universalis.app and XIVAPI in browser tabs, copying prices into spreadsheets or notes, and doing mental math per recipe — slow, error-prone, and most potential profits are never checked because each recipe takes minutes to evaluate by hand.

Alternatives: 1) Universalis (universalis.app) — real market-board prices per item, but no built-in recipe-profitability calculator that compares a craft's total material cost against its sale price across your own tracked costs. 2) Community Google Sheets/Notion crafting trackers — static, require manual price entry, not local-first, and no configurable price-prediction endpoints.

Why this wins: A local-first Python CLI that tracks material costs vs sale prices per recipe, stores everything in local JSON, and exposes configurable endpoints for price prediction lets crafters run profitability checks offline in seconds without juggling browser tabs or hand-entering prices.

VERDICT: BUILD
