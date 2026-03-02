import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


def _to_bool(v: str, default: bool = True) -> bool:
    if v is None:
        return default
    return v.strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass
class Settings:
    api_key: str
    api_secret: str
    base_url: str
    symbol: str

    min_edge_bps: float
    slippage_bps: float
    taker_fee_bps: float
    trade_notional_usd: float
    poll_interval_sec: float

    dry_run: bool


def load_settings() -> Settings:
    return Settings(
        api_key=os.getenv("BINANCE_API_KEY", ""),
        api_secret=os.getenv("BINANCE_API_SECRET", ""),
        base_url=os.getenv("BASE_URL", "https://api.binance.com"),
        symbol=os.getenv("SYMBOL", "USDCUSDT"),
        min_edge_bps=float(os.getenv("MIN_EDGE_BPS", "1.5")),
        slippage_bps=float(os.getenv("SLIPPAGE_BPS", "0.8")),
        taker_fee_bps=float(os.getenv("TAKER_FEE_BPS", "0.0")),
        trade_notional_usd=float(os.getenv("TRADE_NOTIONAL_USD", "1000")),
        poll_interval_sec=float(os.getenv("POLL_INTERVAL_SEC", "2")),
        dry_run=_to_bool(os.getenv("DRY_RUN", "true"), default=True),
    )
