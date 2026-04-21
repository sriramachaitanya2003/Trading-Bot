# Binance Futures Testnet Trading Bot

A clean, modular Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)**. Supports Market, Limit, and Stop-Market orders with structured logging, input validation, and proper error handling.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── __main__.py          # Allows: python -m bot
│   ├── client.py            # Binance REST API wrapper
│   ├── orders.py            # Order placement logic & formatting
│   ├── validators.py        # Input validation
│   ├── logging_config.py    # Structured file + console logging
│   └── cli.py               # CLI entry point (argparse)
├── logs/                    # Auto-created; log files written here
├── .env.example             # Credentials template
├── requirements.txt
└── README.md
```

---

## Setup

### 1. Get Testnet API Credentials

1. Go to [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Log in (GitHub account works)
3. Navigate to **API Key** tab → generate a key pair
4. Copy your **API Key** and **Secret Key**

### 2. Install Dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Configure Credentials

```bash
cp .env.example .env
# Edit .env and fill in your API key and secret
```

`.env` file:
```
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

---

## How to Run

All commands are run from the `trading_bot/` root directory.

### Market Order (BUY)

```bash
python -m bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Market Order (SELL)

```bash
python -m bot --symbol ETHUSDT --side SELL --type MARKET --quantity 0.1
```

### Limit Order (BUY)

```bash
python -m bot --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 55000
```

### Limit Order (SELL)

```bash
python -m bot --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.01 --price 60000
```

### Stop-Market Order (Bonus)

```bash
python -m bot --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.01 --stop-price 65000
```

### Pass credentials inline (overrides .env)

```bash
python -m bot --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01 \
  --api-key YOUR_KEY --api-secret YOUR_SECRET
```

### View help

```bash
python -m bot --help
```

---

## Example Output

```
─────────────────────────────────────────────
  ORDER REQUEST SUMMARY
─────────────────────────────────────────────
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.01
─────────────────────────────────────────────
─────────────────────────────────────────────
  ORDER RESPONSE
─────────────────────────────────────────────
  Order ID   : 4614557854
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Status     : FILLED
  Exec Qty   : 0.01
  Avg Price  : 57432.10
  Client OID : web_pHJXwfhLe7MiNRPEoFCg
─────────────────────────────────────────────
  ✅  Order placed successfully!
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log`.

- **Console**: INFO level and above (clean output)
- **File**: DEBUG level and above (full API request/response details)

Log entries include:
- Every API request with parameters (signature redacted in display)
- Full API response body (first 500 chars)
- Validation errors
- Network/API error details

---

## Error Handling

| Scenario | Behaviour |
|---|---|
| Invalid symbol/side/type | Prints validation error, exits with code 1 |
| Missing price for LIMIT | Prints validation error, exits with code 1 |
| Binance API error (e.g. -2019) | Prints API error message, logs full response |
| Network timeout / connection failure | Prints network error, logs exception |
| Missing API credentials | Prints clear instructions, exits with code 1 |

---

## Assumptions

- Testnet base URL: `https://testnet.binancefuture.com`
- All orders use `positionSide=BOTH` (one-way mode, Testnet default)
- LIMIT orders use `timeInForce=GTC` (Good Till Cancelled)
- Quantity precision is passed as-is; users should check the symbol's lot size filter on the testnet if an order is rejected with `-1111`
- No `python-binance` library used — all API calls are raw REST via `requests` for transparency and minimal dependencies

---

## Requirements

- Python 3.8+
- `requests` — HTTP client
- `python-dotenv` — loads `.env` credentials
