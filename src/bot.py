import json
import time
from datetime import datetime, timezone
from pathlib import Path

from .binance_client import BinanceClient
from .config import load_settings
from .strategy import generate_signal


LOG_DIR = Path("binance_stablecoin_arb/logs")
LOG_DIR.mkdir(parents=True, exist_ok=True)


def log_event(event: dict):
    p = LOG_DIR / "bot.log.jsonl"
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(event, ensure_ascii=False) + "\n")


def now_iso():
    return datetime.now(timezone.utc).isoformat()


def main():
    cfg = load_settings()
    client = BinanceClient(cfg.base_url, cfg.api_key, cfg.api_secret)

    print(f"[START] symbol={cfg.symbol} dry_run={cfg.dry_run}")

    while True:
        try:
            t0 = time.time()
            t = client.get_book_ticker(cfg.symbol)
            bid = float(t["bidPrice"])
            ask = float(t["askPrice"])

            signal = generate_signal(
                bid=bid,
                ask=ask,
                min_edge_bps=cfg.min_edge_bps,
                slippage_bps=cfg.slippage_bps,
                taker_fee_bps=cfg.taker_fee_bps,
            )

            event = {
                "ts": now_iso(),
                "symbol": cfg.symbol,
                "bid": bid,
                "ask": ask,
                "edge_bps": signal.edge_bps,
                "signal": signal.should_trade,
                "side": signal.side,
                "reason": signal.reason,
                "dry_run": cfg.dry_run,
            }

            if signal.should_trade:
                if cfg.dry_run:
                    event["action"] = "SIMULATED_ORDER"
                    event["quote_qty"] = cfg.trade_notional_usd
                else:
                    # 警告：实盘前请确保风控到位
                    order = client.place_market_order(
                        symbol=cfg.symbol,
                        side=signal.side,
                        quote_qty=cfg.trade_notional_usd,
                    )
                    event["action"] = "LIVE_ORDER"
                    event["order"] = order
            else:
                event["action"] = "SKIP"

            log_event(event)
            elapsed = time.time() - t0
            print(
                f"[{event['ts']}] bid={bid:.6f} ask={ask:.6f} edge={signal.edge_bps:.4f}bps action={event['action']} elapsed={elapsed:.3f}s"
            )

        except Exception as e:
            err = {"ts": now_iso(), "action": "ERROR", "error": str(e)}
            log_event(err)
            print(f"[ERROR] {e}")

        time.sleep(cfg.poll_interval_sec)


if __name__ == "__main__":
    main()
