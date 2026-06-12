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

## Setup & Installation

### 1. Prerequisites
Ensure you have Python 3.8+ installed.

### 2. Install Dependencies
Clone/navigate to the project directory and install the required dependencies:
```bash
pip install -r requirements.txt
```

### 3. Configuration
1. Register and generate API credentials on the [Binance Futures Testnet](https://testnet.binancefuture.com).
2. Copy `.env.template` to a new file named `.env`:
   ```bash
   copy .env.template .env
   ```
3. Open `.env` and fill in your Testnet API credentials:
   ```ini
   BINANCE_API_KEY=your_testnet_api_key_here
   BINANCE_API_SECRET=your_testnet_api_secret_here
   ```

---

## Usage Instructions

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

### Examples

#### Place a MARKET Buy Order
```bash
python -m src.cli BTCUSDT BUY MARKET 0.002
```

#### Place a LIMIT Sell Order
```bash
python -m src.cli BTCUSDT SELL LIMIT 0.005 --price 98500
```

#### Error Example (Missing Price for LIMIT order)
```bash
python -m src.cli BTCUSDT BUY LIMIT 0.001
# Error: --price option is required when using LIMIT order type.
```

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
