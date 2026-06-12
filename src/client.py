import hmac
import hashlib
import time
import requests
from urllib.parse import urlencode
from src.logger import logger

class BinanceError(Exception):
    """Base exception for all Binance Client errors."""
    pass

class BinanceValidationError(BinanceError):
    """Exception raised for client-side validation errors."""
    pass

class BinanceNetworkError(BinanceError):
    """Exception raised for connection or network level failures."""
    pass

class BinanceAPIError(BinanceError):
    """Exception raised when the Binance API returns an error response."""
    def __init__(self, code: int, message: str, status_code: int = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        super().__init__(f"Binance API Error {code}: {message} (HTTP {status_code})")

class BinanceFuturesClient:
    """
    HTTP client for Binance USDT-M Futures Testnet API.
    """
    def __init__(self, api_key: str, api_secret: str, base_url: str = "https://testnet.binancefuture.com"):
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url.rstrip("/")
        
        if not self.api_key or not self.api_secret:
            raise BinanceValidationError("API Key and Secret must be provided.")

    def _sign_request(self, params: dict) -> str:
        """
        Generates HMAC-SHA256 signature from the query string parameters.
        """
        query_string = urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def _send_post_request(self, endpoint: str, params: dict) -> dict:
        """
        Sends a signed POST request to the specified endpoint.
        """
        url = f"{self.base_url}{endpoint}"
        
        # Inject timestamp in milliseconds
        params["timestamp"] = int(time.time() * 1000)
        
        # Generate signature
        signature = self._sign_request(params)
        
        # Construct the query string. The signature must be the last parameter.
        full_query = f"{urlencode(params)}&signature={signature}"
        
        headers = {
            "X-MBX-APIKEY": self.api_key,
            "Content-Type": "application/x-www-form-urlencoded"
        }
        
        # Logging parameters (obscuring signature/keys for safety)
        log_params = {k: v for k, v in params.items() if k not in ["timestamp"]}
        logger.debug(f"API Request -> POST {url} | Parameters: {log_params}")
        
        try:
            # Send the requests. The parameters must be in the query string for signed requests.
            response = requests.post(f"{url}?{full_query}", headers=headers, timeout=15)
            
            logger.debug(f"API Response -> Status: {response.status_code} | Body: {response.text}")
            
            # Parse JSON
            try:
                response_json = response.json()
            except ValueError as e:
                logger.error(f"Failed to parse JSON response: {response.text}")
                raise BinanceAPIError(
                    code=-1,
                    message=f"Invalid JSON response: {response.text}",
                    status_code=response.status_code
                ) from e
                
            if response.status_code != 200:
                code = response_json.get("code", -1)
                msg = response_json.get("msg", "Unknown error occurred")
                logger.error(f"Binance API returned error status {response.status_code}: code={code}, msg={msg}")
                raise BinanceAPIError(code=code, message=msg, status_code=response.status_code)
                
            return response_json
            
        except requests.exceptions.Timeout as e:
            logger.error(f"Connection timeout while communicating with Binance: {e}")
            raise BinanceNetworkError(f"Connection timeout: {e}") from e
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error while communicating with Binance: {e}")
            raise BinanceNetworkError(f"Network error: {e}") from e

    def place_order(self, symbol: str, side: str, order_type: str, quantity: float, price: float = None, time_in_force: str = "GTC") -> dict:
        """
        Places a Market or Limit order on Binance Futures (USDT-M).
        """
        # Local validations
        symbol = symbol.upper().strip()
        side = side.upper().strip()
        order_type = order_type.upper().strip()
        
        if side not in ["BUY", "SELL"]:
            raise BinanceValidationError(f"Invalid side: '{side}'. Side must be BUY or SELL.")
            
        if order_type not in ["MARKET", "LIMIT"]:
            raise BinanceValidationError(f"Invalid order type: '{order_type}'. Type must be MARKET or LIMIT.")
            
        if quantity <= 0:
            raise BinanceValidationError(f"Quantity must be a positive number. Got {quantity}.")
            
        params = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": str(quantity)
        }
        
        if order_type == "LIMIT":
            if price is None or price <= 0:
                raise BinanceValidationError("Price must be a positive number for LIMIT orders.")
            params["price"] = str(price)
            params["timeInForce"] = time_in_force

        logger.info(f"Preparing to place {side} {order_type} order for {quantity} {symbol}")
        endpoint = "/fapi/v1/order"
        return self._send_post_request(endpoint, params)
