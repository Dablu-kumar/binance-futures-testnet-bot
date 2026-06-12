import unittest
from unittest.mock import patch, MagicMock
import requests
from src.client import (
    BinanceFuturesClient,
    BinanceValidationError,
    BinanceAPIError,
    BinanceNetworkError,
)

class TestBinanceFuturesClient(unittest.TestCase):
    def setUp(self):
        self.api_key = "test_api_key"
        self.api_secret = "test_api_secret"
        self.client = BinanceFuturesClient(self.api_key, self.api_secret)

    def test_initialization_failures(self):
        """Test client raises validation error when credentials are empty."""
        with self.assertRaises(BinanceValidationError):
            BinanceFuturesClient("", "secret")
        with self.assertRaises(BinanceValidationError):
            BinanceFuturesClient("key", "")

    def test_sign_request(self):
        """Test that HMAC SHA256 signatures are generated successfully."""
        params = {"symbol": "BTCUSDT", "side": "BUY", "timestamp": 1600000000000}
        signature = self.client._sign_request(params)
        self.assertIsInstance(signature, str)
        self.assertEqual(len(signature), 64)  # Hex representation of SHA256 is 64 chars

    def test_validation_invalid_side(self):
        """Test order validation rejects invalid side parameter."""
        with self.assertRaises(BinanceValidationError) as ctx:
            self.client.place_order("BTCUSDT", "HOLD", "MARKET", 1.0)
        self.assertIn("Side must be BUY or SELL", str(ctx.exception))

    def test_validation_invalid_type(self):
        """Test order validation rejects invalid order type."""
        with self.assertRaises(BinanceValidationError) as ctx:
            self.client.place_order("BTCUSDT", "BUY", "STOP_LOSS", 1.0)
        self.assertIn("Type must be MARKET or LIMIT", str(ctx.exception))

    def test_validation_invalid_quantity(self):
        """Test order validation rejects negative/zero quantity."""
        with self.assertRaises(BinanceValidationError) as ctx:
            self.client.place_order("BTCUSDT", "BUY", "MARKET", 0.0)
        self.assertIn("Quantity must be a positive number", str(ctx.exception))

    def test_validation_missing_price_for_limit(self):
        """Test LIMIT orders require a price."""
        with self.assertRaises(BinanceValidationError) as ctx:
            self.client.place_order("BTCUSDT", "BUY", "LIMIT", 1.0)
        self.assertIn("Price must be a positive number for LIMIT orders", str(ctx.exception))

    @patch("requests.post")
    def test_place_market_order_success(self, mock_post):
        """Test successful execution of a MARKET order."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "orderId": 12345,
            "status": "FILLED",
            "executedQty": "0.1",
            "avgPrice": "50000.0",
        }
        mock_post.return_value = mock_response

        res = self.client.place_order("BTCUSDT", "BUY", "MARKET", 0.1)
        self.assertEqual(res["orderId"], 12345)
        self.assertEqual(res["status"], "FILLED")
        mock_post.assert_called_once()

    @patch("requests.post")
    def test_place_limit_order_success(self, mock_post):
        """Test successful execution of a LIMIT order with prices."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "orderId": 12346,
            "status": "NEW",
            "executedQty": "0.0",
            "avgPrice": "0.0",
        }
        mock_post.return_value = mock_response

        res = self.client.place_order("BTCUSDT", "SELL", "LIMIT", 0.1, price=60000.0)
        self.assertEqual(res["orderId"], 12346)
        self.assertEqual(res["status"], "NEW")
        mock_post.assert_called_once()
        
        # Verify that price and timeInForce are present in the called endpoint URL/query parameters
        call_args, _ = mock_post.call_args
        url_called = call_args[0]
        self.assertIn("price=60000.0", url_called)
        self.assertIn("timeInForce=GTC", url_called)

    @patch("requests.post")
    def test_api_error_handling(self, mock_post):
        """Test client raises BinanceAPIError when status code is not 200."""
        mock_response = MagicMock()
        mock_response.status_code = 400
        mock_response.json.return_value = {
            "code": -1102,
            "msg": "Mandatory parameter 'symbol' was not sent, is empty, or malformed.",
        }
        mock_post.return_value = mock_response

        with self.assertRaises(BinanceAPIError) as ctx:
            self.client.place_order("BTCUSDT", "BUY", "MARKET", 0.1)
        self.assertEqual(ctx.exception.code, -1102)
        self.assertEqual(ctx.exception.status_code, 400)

    @patch("requests.post")
    def test_network_timeout(self, mock_post):
        """Test client raises BinanceNetworkError when request times out."""
        mock_post.side_effect = requests.exceptions.Timeout("Connection timed out")
        with self.assertRaises(BinanceNetworkError):
            self.client.place_order("BTCUSDT", "BUY", "MARKET", 0.1)
