import hashlib
import hmac
import time
from urllib.parse import urlencode

import requests


class BinanceClient:
    def __init__(self, base_url: str, api_key: str = "", api_secret: str = ""):
        self.base_url = base_url.rstrip("/")
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()

    def _headers(self):
        h = {"Content-Type": "application/json"}
        if self.api_key:
            h["X-MBX-APIKEY"] = self.api_key
        return h

    def _sign(self, params: dict) -> str:
        query = urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def get_book_ticker(self, symbol: str) -> dict:
        url = f"{self.base_url}/api/v3/ticker/bookTicker"
        resp = self.session.get(url, params={"symbol": symbol}, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def get_depth(self, symbol: str, limit: int = 20) -> dict:
        url = f"{self.base_url}/api/v3/depth"
        resp = self.session.get(url, params={"symbol": symbol, "limit": limit}, timeout=10)
        resp.raise_for_status()
        return resp.json()

    def place_market_order(self, symbol: str, side: str, quote_qty: float) -> dict:
        """
        side: BUY or SELL
        quote_qty: quoteOrderQty (USDT side for USDCUSDT)
        """
        if not self.api_key or not self.api_secret:
            raise RuntimeError("Missing API credentials")

        params = {
            "symbol": symbol,
            "side": side,
            "type": "MARKET",
            "quoteOrderQty": f"{quote_qty:.8f}",
            "timestamp": int(time.time() * 1000),
        }
        params["signature"] = self._sign(params)

        url = f"{self.base_url}/api/v3/order"
        resp = self.session.post(url, headers=self._headers(), params=params, timeout=10)
        resp.raise_for_status()
        return resp.json()
