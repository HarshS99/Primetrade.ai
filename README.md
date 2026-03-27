# Binance Futures Testnet — Trading Bot

A lightweight Python CLI trading bot for placing **Market**, **Limit**, and **Stop-Limit** orders on the [Binance USDT-M Futures Testnet](https://testnet.binancefuture.com).

Built with a clean, layered architecture — no Binance SDK required, just `requests`.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # HMAC-SHA256 signed REST client
│   ├── orders.py          # order placement logic + pretty output
│   ├── validators.py      # input validation with descriptive errors
│   └── logging_config.py  # rotating file + console logging
├── logs/
│   └── trading_bot.log    # generated at runtime
├── cli.py                 # CLI entry point (argparse)
├── requirements.txt
└── README.md
```

---

## Setup

### 1 — Prerequisites

- Python 3.9+
- A Binance Futures Testnet account → [testnet.binancefuture.com](https://testnet.binancefuture.com)
- Testnet API key + secret

### 2 — Clone & Install

```bash
git clone <repo-url>
cd trading_bot

python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

### 3 — Set Credentials

**Option A — Environment variables (recommended)**

```bash
export BINANCE_API_KEY="your_testnet_api_key"
export BINANCE_API_SECRET="your_testnet_api_secret"
```

**Option B — `.env` file** (dotenv support is built in via `python-dotenv`)

```env
BINANCE_API_KEY=your_testnet_api_key
BINANCE_API_SECRET=your_testnet_api_secret
```

**Option C — CLI flags**

```bash
python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET ...
```

---

## Usage

All commands are run from the `trading_bot/` directory.

### Test connectivity

```bash
python cli.py --ping
```

### Place a Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

### Place a Limit Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 90000
```

### Place a Stop-Limit Order (Bonus)

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 85000 --stop-price 84500
```

### Interactive Mode (Guided Prompts)

```bash
python cli.py --interactive
```

### Help

```bash
python cli.py --help
```

---

## Output Example

```
┌─────────── Order Request ───────────
│  Symbol    : BTCUSDT
│  Side      : BUY
│  Type      : MARKET
│  Quantity  : 0.001
└─────────────────────────────────────
┌─────────── Order Response ──────────
│  Order ID    : 3951342164
│  Client ID   : x-abc123
│  Symbol      : BTCUSDT
│  Side        : BUY
│  Type        : MARKET
│  Status      : FILLED
│  Executed Qty: 0.001
│  Avg Price   : 84321.50
│  Price       : 0
│  Time In Force: GTC
└─────────────────────────────────────
✅ Order placed successfully!
```

---

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log` (rotating, max 5 MB × 3 backups).

Console output is INFO-level; file output is DEBUG-level (includes full request/response details).

---

## Order Types Supported

| Type         | Required Params                       |
|--------------|---------------------------------------|
| `MARKET`     | symbol, side, quantity                |
| `LIMIT`      | symbol, side, quantity, price         |
| `STOP_LIMIT` | symbol, side, quantity, price, stop-price |

---

## Assumptions

- All orders use the Binance **USDT-M Futures Testnet** (`https://testnet.binancefuture.com`).
- Quantity precision is passed through as-is; the Binance API will reject values that violate per-symbol step size rules.
- `STOP_LIMIT` maps to Binance futures `type=STOP` (stop-limit), not `STOP_MARKET`.
- Time-in-force defaults to `GTC` (Good Till Cancelled) for LIMIT and STOP_LIMIT orders.

---

## Error Handling

- **Validation errors** — caught before any API call, with a descriptive message.
- **API errors** — `BinanceClientError` is raised with the Binance error code and message.
- **Network errors** — `requests.RequestException` subclasses are caught and logged.
- All errors exit with code `1`; success exits with code `0`.
