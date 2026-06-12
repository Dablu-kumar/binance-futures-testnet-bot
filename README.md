# Binance Futures Testnet Trading Bot CLI

A lightweight, robust Python command-line utility for placing Market and Limit orders on the Binance Futures Testnet (USDT-M) with input validation, exception handling, and persistent logging.

## Features

- **Order Management**: Supports placing both `MARKET` and `LIMIT` orders on the Binance Futures Testnet (USDT-M).
- **Sides Supported**: Both `BUY` and `SELL` sides.
- **Robust Validation**: Rejects malformed requests (e.g. invalid side, non-positive quantity or price, and missing price for LIMIT orders) before hitting the API.
- **Signing**: Automatically signs requests with HMAC-SHA256 using API Secret as per Binance standard rules.
- **Double Logging**: 
  - Standard user-friendly info messages output to Console.
  - Detailed debugging data (full requests, raw response JSON payloads, timestamps, error traces) stored in `bot.log`.
- **Fully Tested**: Full mock-based unit and integration test suite using `pytest`.

## Project Structure

```text
binance-futures-bot/
│
├── src/
│   ├── __init__.py
│   ├── client.py     # API client layer with signing & exception handling
│   ├── cli.py        # CLI interface using Click with input validation
│   └── logger.py     # Logging configuration (Console + bot.log file)
│
├── tests/
│   ├── test_client.py# Tests for BinanceFuturesClient
│   └── test_cli.py   # Tests for Command/CLI layer and validation
│
├── .env.template     # Template env configuration
├── requirements.txt  # Dependencies list
└── README.md         # Setup and usage guide
```

Instructions

Run the bot CLI using `python -m src.cli` with positional arguments:

```bash
python -m src.cli [SYMBOL] [SIDE] [ORDER_TYPE] [QUANTITY] [OPTIONS]
```

### Positional Arguments
- `SYMBOL`: The trading pair symbol (e.g. `BTCUSDT`, `ETHUSDT`). Case-insensitive.
- `SIDE`: Order direction, must be `BUY` or `SELL`. Case-insensitive.
- `ORDER_TYPE`: Type of order, must be `MARKET` or `LIMIT`. Case-insensitive.
- `QUANTITY`: Number of contracts/units to trade (must be a positive decimal/integer).

### Options
- `--price <float>`: Required for `LIMIT` orders. Rejects if omitted or <= 0.

---


## Running the Tests

To run the unit tests, run `pytest` from the root directory:

```bash
python -m pytest
```

---

## Logging

All activities are logged:
- **Console output** shows high-level success/error logs.
- **`bot.log`** file (in the project root) logs detailed debug messages, including requests made, timestamps, full signed URL queries, raw API response payloads, and exception stack traces if errors occur.
