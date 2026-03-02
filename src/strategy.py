from dataclasses import dataclass


@dataclass
class Signal:
    should_trade: bool
    side: str
    edge_bps: float
    reason: str


def compute_edge_bps(bid: float, ask: float, slippage_bps: float, taker_fee_bps: float) -> float:
    """
    粗略估算：
    稳定币对做短时套利时，理论空间近似来自 mid 回归 + 偏离。
    这里简化为 spread 反向捕捉空间：
      raw_edge ≈ (ask - bid)/mid * 10000 的可逆机会一部分
    实战应替换成更严格的成交模型。
    """
    mid = (bid + ask) / 2
    spread_bps = (ask - bid) / mid * 10000

    # 假设可抓取 spread 的 50%（保守）
    raw_edge = spread_bps * 0.5

    total_cost = slippage_bps + taker_fee_bps
    return raw_edge - total_cost


def generate_signal(
    bid: float,
    ask: float,
    min_edge_bps: float,
    slippage_bps: float,
    taker_fee_bps: float,
) -> Signal:
    edge = compute_edge_bps(bid, ask, slippage_bps, taker_fee_bps)
    if edge >= min_edge_bps:
        # 简化：默认先尝试 BUY（买入USDC）
        return Signal(True, "BUY", edge, f"edge {edge:.4f} bps >= threshold {min_edge_bps}")
    return Signal(False, "NONE", edge, f"edge {edge:.4f} bps < threshold {min_edge_bps}")
