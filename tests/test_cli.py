import unittest
from unittest.mock import patch, MagicMock
from click.testing import CliRunner
from src.cli import place_order_cli

class TestBinanceFuturesCLI(unittest.TestCase):
    def setUp(self):
        self.runner = CliRunner()

    @patch("os.getenv")
    def test_cli_missing_credentials(self, mock_getenv):
        """Test CLI error output when environment variables are missing."""
        mock_getenv.return_value = None
        result = self.runner.invoke(
            place_order_cli, ["BTCUSDT", "BUY", "MARKET", "0.001"]
        )
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn(
            "Error: BINANCE_API_KEY or BINANCE_API_SECRET not found in environment",
            result.output,
        )

    @patch("src.cli.BinanceFuturesClient")
    @patch.dict(
        "os.environ",
        {"BINANCE_API_KEY": "dummy_key", "BINANCE_API_SECRET": "dummy_secret"},
    )
    def test_cli_market_order_success(self, mock_client_class):
        """Test that a MARKET order prints order summary, success, and response details."""
        mock_client = MagicMock()
        mock_client.place_order.return_value = {
            "orderId": 99999,
            "status": "FILLED",
            "executedQty": "0.001",
            "avgPrice": "62000.5",
        }
        mock_client_class.return_value = mock_client

        result = self.runner.invoke(
            place_order_cli, ["BTCUSDT", "BUY", "MARKET", "0.001"]
        )
        self.assertEqual(result.exit_code, 0)

        # Verify summary output
        self.assertIn("=== Order Request Summary ===", result.output)
        self.assertIn("Symbol:     BTCUSDT", result.output)
        self.assertIn("Side:       BUY", result.output)
        self.assertIn("Type:       MARKET", result.output)

        # Verify success message and response details
        self.assertIn("Success: Order placed successfully!", result.output)
        self.assertIn("=== Order Response Details ===", result.output)
        self.assertIn("Order ID:     99999", result.output)
        self.assertIn("Status:       FILLED", result.output)
        self.assertIn("Executed Qty: 0.001", result.output)
        self.assertIn("Avg Price:    62000.5", result.output)

        # Verify that client was called with correct parameters
        mock_client.place_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001,
            price=None,
        )

    @patch("src.cli.BinanceFuturesClient")
    @patch.dict(
        "os.environ",
        {"BINANCE_API_KEY": "dummy_key", "BINANCE_API_SECRET": "dummy_secret"},
    )
    def test_cli_limit_order_success(self, mock_client_class):
        """Test that a LIMIT order requires price option and runs successfully."""
        mock_client = MagicMock()
        mock_client.place_order.return_value = {
            "orderId": 88888,
            "status": "NEW",
            "executedQty": "0.0",
            "avgPrice": "0.0",
        }
        mock_client_class.return_value = mock_client

        result = self.runner.invoke(
            place_order_cli,
            ["BTCUSDT", "SELL", "LIMIT", "0.002", "--price", "65000.0"],
        )
        self.assertEqual(result.exit_code, 0)

        self.assertIn("Type:       LIMIT", result.output)
        self.assertIn("Price:      65000.0", result.output)
        self.assertIn("Order ID:     88888", result.output)

        mock_client.place_order.assert_called_once_with(
            symbol="BTCUSDT",
            side="SELL",
            order_type="LIMIT",
            quantity=0.002,
            price=65000.0,
        )

    @patch.dict(
        "os.environ",
        {"BINANCE_API_KEY": "dummy_key", "BINANCE_API_SECRET": "dummy_secret"},
    )
    def test_cli_limit_order_missing_price(self):
        """Test LIMIT order errors out if --price option is missing."""
        result = self.runner.invoke(
            place_order_cli, ["BTCUSDT", "BUY", "LIMIT", "0.001"]
        )
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn(
            "Error: --price option is required when using LIMIT order type.",
            result.output,
        )

    @patch.dict(
        "os.environ",
        {"BINANCE_API_KEY": "dummy_key", "BINANCE_API_SECRET": "dummy_secret"},
    )
    def test_cli_invalid_side(self):
        """Test side parameter only accepts BUY/SELL."""
        result = self.runner.invoke(
            place_order_cli, ["BTCUSDT", "HOLD", "MARKET", "0.001"]
        )
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("is not one of 'buy', 'sell'", result.output)

    @patch.dict(
        "os.environ",
        {"BINANCE_API_KEY": "dummy_key", "BINANCE_API_SECRET": "dummy_secret"},
    )
    def test_cli_invalid_type(self):
        """Test order_type parameter only accepts MARKET/LIMIT."""
        result = self.runner.invoke(
            place_order_cli, ["BTCUSDT", "BUY", "STOP", "0.001"]
        )
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("is not one of 'market', 'limit'", result.output)

    @patch.dict(
        "os.environ",
        {"BINANCE_API_KEY": "dummy_key", "BINANCE_API_SECRET": "dummy_secret"},
    )
    def test_cli_invalid_quantity(self):
        """Test quantity must be a positive float."""
        result = self.runner.invoke(
            place_order_cli, ["BTCUSDT", "BUY", "MARKET", "--", "-0.001"]
        )
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Quantity must be greater than zero", result.output)

    @patch.dict(
        "os.environ",
        {"BINANCE_API_KEY": "dummy_key", "BINANCE_API_SECRET": "dummy_secret"},
    )
    def test_cli_invalid_price(self):
        """Test price must be a positive float."""
        result = self.runner.invoke(
            place_order_cli,
            ["BTCUSDT", "BUY", "LIMIT", "0.001", "--price", "-10.0"],
        )
        self.assertNotEqual(result.exit_code, 0)
        self.assertIn("Error: Price must be a positive number.", result.output)
