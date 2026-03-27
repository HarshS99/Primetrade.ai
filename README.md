# 🤖 Binance Futures Trading Bot

> A lightweight, production-structured Python CLI bot for placing orders on **Binance USDT-M Futures** (Demo/Testnet). Built with clean layered architecture, HMAC-SHA256 signing, structured logging, and comprehensive input validation — no third-party Binance SDK required.

---

## 📋 Table of Contents

- [Features](#features)
- [Project Structure](#project-structure)
- [Setup](#setup)
- [Configuration](#configuration)
- [Usage](#usage)
- [Order Types](#order-types)
- [Output Example](#output-example)
- [Logging](#logging)
- [Error Handling](#error-handling)
- [Assumptions](#assumptions)

---

## ✨ Features

| Feature | Details |
|---------|---------|
| **Order Types** | MARKET, LIMIT, STOP_LIMIT (bonus) |
| **Sides** | BUY and SELL |
| **Auth** | HMAC-SHA256 signed requests — no SDK dependency |
| **CLI** | `argparse` with flags or `--interactive` guided mode (bonus) |
| **Validation** | Pre-flight input checks with descriptive error messages |
| **Logging** | Rotating file log (DEBUG) + console (WARNING), all API calls traced |
| **Error Handling** | API errors, network failures, and validation errors all handled gracefully |

---

## 📁 Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # HMAC-SHA256 REST client — signs & sends requests
│   ├── orders.py          # Order placement logic + formatted output
│   ├── validators.py      # Input validation with descriptive errors
│   ├── logging_config.py  # Rotating file handler + console handler
│   └── env_loader.py      # .env file support via python-dotenv
├── logs/
│   ├── trading_bot.log           # Full rotating log (auto-generated)
│   ├── market_order_sample.log   # Real MARKET order log
│   └── limit_order_sample.log    # Real LIMIT order log
├── cli.py                 # CLI entry point
├── .env.example           # Credential template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup

### Prerequisites

- Python 3.9+
- A [Binance Futures Demo](https://demo-fapi.binance.com) account with API credentials

### Install

```bash
git clone https://github.com/HarshS99/Primetrade.ai.git
cd Primetrade.ai/trading_bot

python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

---

## 🔑 Configuration

Credentials are resolved in this priority order: **CLI flags → `.env` file → environment variables**

**Option A — `.env` file (recommended)**

```bash
cp .env.example .env
# Edit .env and fill in your keys
```

```env
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

**Option B — Environment variables**

```bash
export BINANCE_API_KEY="your_api_key"
export BINANCE_API_SECRET="your_api_secret"
```

**Option C — CLI flags**

```bash
python cli.py --api-key YOUR_KEY --api-secret YOUR_SECRET ...
```

---

## 🚀 Usage

All commands are run from the `trading_bot/` directory with the venv activated.

### Test Connectivity

```bash
python cli.py --ping
```

### Place a Market Order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.002
```

### Place a Limit Order

```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.002 --price 90000
```

### Place a Stop-Limit Order *(bonus)*

```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT \
  --quantity 0.002 --price 85000 --stop-price 84500
```

### Interactive Guided Mode *(bonus)*

```bash
python cli.py --interactive
```

Prompts you step-by-step for symbol, side, type, quantity, and price — with inline validation.

### Full Help

```bash
python cli.py --help
```

---

## 📊 Order Types

| Type | Required Args | Description |
|------|--------------|-------------|
| `MARKET` | `--quantity` | Executes immediately at best available price |
| `LIMIT` | `--quantity`, `--price` | Rests on the book until price is hit |
| `STOP_LIMIT` | `--quantity`, `--price`, `--stop-price` | Triggers a limit order when stop price is reached |

---

## 🖥️ Output Example

```
┌─────────── Order Request ───────────
│  Symbol    : BTCUSDT
│  Side      : BUY
│  Type      : MARKET
│  Quantity  : 0.002
└─────────────────────────────────────
┌─────────── Order Response ──────────
│  Order ID    : 13000006496
│  Client ID   : rZUDw4YHi4YudM7RkEkR3H
│  Symbol      : BTCUSDT
│  Side        : BUY
│  Type        : MARKET
│  Status      : NEW
│  Executed Qty: 0.000
│  Avg Price   : 0.00
│  Price       : 0.00
│  Time In Force: GTC
└─────────────────────────────────────
✅ Order placed successfully!
```

---

## 📝 Logging

| Handler | Level | Destination |
|---------|-------|-------------|
| File | `DEBUG` | `logs/trading_bot.log` (rotating, 5 MB × 3 backups) |
| Console | `WARNING` | Terminal (errors only — order details shown via `print`) |

The file log captures full API request parameters, raw JSON responses, HMAC signatures, and all errors for complete auditability.

---

## 🛡️ Error Handling

| Error Type | Behaviour |
|-----------|-----------|
| Invalid input | Caught pre-flight by `validators.py`, descriptive message, exits with code `1` |
| Binance API error | `BinanceClientError` raised with error code + message from Binance |
| Network failure | `requests.RequestException` caught, logged, re-raised |
| Missing credentials | Clear message shown, exits with code `1` |

---

## 📌 Assumptions

- All orders target **Binance USDT-M Futures Demo** (`https://demo-fapi.binance.com`)
- Quantity precision is passed as-is; Binance rejects values violating per-symbol step sizes
- `STOP_LIMIT` maps to Binance `type=STOP` (stop-limit), not `STOP_MARKET`
- Time-in-force defaults to `GTC` (Good Till Cancelled) for LIMIT and STOP_LIMIT orders
- Minimum notional value enforced by Binance is **$100** per order

---

## 📦 Requirements

```
requests>=2.31.0
python-dotenv>=1.0.0
```
