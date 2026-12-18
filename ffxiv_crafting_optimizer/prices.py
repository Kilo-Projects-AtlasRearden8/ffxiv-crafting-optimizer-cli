"""Price fetching with configurable prediction endpoints and local fallback."""

import json
import urllib.parse
import urllib.request
from typing import List, Optional


class PriceFetcher:
    """Resolves an item's gil price.

    Resolution order:
    1. Try each configured price-prediction endpoint in order.
    2. Fall back to a locally tracked price from the DataStore.
    3. Return None when no source can supply a price.

    Network failures are swallowed so the CLI works offline with local prices.
    """

    def __init__(self, endpoints: List[dict], store=None):
        self.endpoints = list(endpoints or [])
        self.store = store

    def fetch(self, item: str) -> Optional[int]:
        for endpoint in self.endpoints:
            price = self._fetch_from_endpoint(endpoint, item)
            if price is not None:
                return price
        if self.store is not None:
            return self.store.get_price(item)
        return None

    @staticmethod
    def _fetch_from_endpoint(endpoint: dict, item: str) -> Optional[int]:
        base = endpoint.get("url", "").rstrip("/")
        if not base:
            return None
        url = base + "/price?" + urllib.parse.urlencode({"item": item})
        try:
            with urllib.request.urlopen(url, timeout=3) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except Exception:
            return None
        if not isinstance(payload, dict):
            return None
        price = payload.get("price") or payload.get("gil")
        if price is None:
            return None
        try:
            return int(price)
        except (TypeError, ValueError):
            return None
