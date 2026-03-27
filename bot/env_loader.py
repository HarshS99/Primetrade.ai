"""
.env loader — automatically loads BINANCE_API_KEY and BINANCE_API_SECRET
from a .env file in the trading_bot/ directory if python-dotenv is available.

Import this module at the top of cli.py to activate .env support.
"""

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv is optional; users can use env vars directly
