import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from .logging_config import setup_logger

logger = setup_logger("trading_bot.client")

BASE_URL = "https://testnet.binancefuture.com"


class BinanceClientError(Exception):
    """Raised when the Binance API returns an error response."""
    pass


class NetworkError(Exception):
    """Raised on connection/timeout failures."""
    pass


class BinanceFuturesClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str, base_url: str = BASE_URL):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Append timestamp and HMAC-SHA256 signature to params."""
        params["timestamp"] = int(time.time() * 1000)
        query_string = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _request(self, method: str, endpoint: str, params: Dict[str, Any]) -> Dict[str, Any]:
        url = f"{self.base_url}{endpoint}"
        signed_params = self._sign(params)

        logger.debug("API REQUEST  | %s %s | params=%s", method.upper(), endpoint, signed_params)

        try:
            if method.upper() == "POST":
                response = self.session.post(url, data=signed_params, timeout=10)
            elif method.upper() == "GET":
                response = self.session.get(url, params=signed_params, timeout=10)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
        except requests.exceptions.ConnectionError as e:
            logger.error("Network connection error: %s", e)
            raise NetworkError(f"Could not connect to Binance API: {e}") from e
        except requests.exceptions.Timeout as e:
            logger.error("Request timed out: %s", e)
            raise NetworkError(f"Request timed out: {e}") from e

        logger.debug(
            "API RESPONSE | status=%d | body=%s",
            response.status_code,
            response.text[:500],
        )

        try:
            data = response.json()
        except ValueError:
            logger.error("Non-JSON response received: %s", response.text)
            raise BinanceClientError(f"Non-JSON response: {response.text}")

        if response.status_code != 200:
            code = data.get("code", response.status_code)
            msg = data.get("msg", response.text)
            logger.error("API error | code=%s | msg=%s", code, msg)
            raise BinanceClientError(f"Binance API error [{code}]: {msg}")

        return data

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
    ) -> Dict[str, Any]:
        """Place a futures order on Binance Testnet."""
        params: Dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": quantity,
        }

        if order_type == "LIMIT":
            if price is None:
                raise ValueError("Price is required for LIMIT orders.")
            params["price"] = price
            params["timeInForce"] = "GTC"

        if order_type == "STOP_MARKET":
            if stop_price is None:
                raise ValueError("Stop price is required for STOP_MARKET orders.")
            params["stopPrice"] = stop_price

        return self._request("POST", "/fapi/v1/order", params)

    def get_account_info(self) -> Dict[str, Any]:
        """Fetch futures account information."""
        return self._request("GET", "/fapi/v2/account", {})

    def get_exchange_info(self) -> Dict[str, Any]:
        """Fetch exchange trading rules (no auth required)."""
        response = self.session.get(f"{self.base_url}/fapi/v1/exchangeInfo", timeout=10)
        return response.json()
