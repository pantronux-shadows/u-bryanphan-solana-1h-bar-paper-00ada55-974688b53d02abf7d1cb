import os
import sys
from functools import cmp_to_key

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

LOOKBACK_BARS = 24
MOMENTUM_TOP_N = 3
MAX_SLIPPAGE_BPS = 10_000

history = {}
next_rebalance = LOOKBACK_BARS
entering = None

def slots(state):
    return min(MOMENTUM_TOP_N, state.hello["caps"]["max_open_positions"], state.hello["caps"]["max_orders_per_bar"])

def target(state, seq):
    ranked = []
    for symbol_info in state.hello["symbols"]:
        symbol = symbol_info["symbol"]
        closes = history.get(symbol)
        if closes is None or seq >= len(closes) or seq - LOOKBACK_BARS < 0:
            continue
        now = closes[seq]
        then = closes[seq - LOOKBACK_BARS]
        if now is not None and then is not None:
            ranked.append({"symbol": symbol, "now": now, "then": then})
    
    def compare(a, b):
        l = a["now"] * b["then"]
        r = b["now"] * a["then"]
        if l > r:
            return -1
        if l < r:
            return 1
        return 0

    ranked.sort(key=cmp_to_key(compare))
    n = slots(state)
    return [x["symbol"] for x in ranked[:n]]

def buys(state, symbols):
    caps = state.hello["caps"]
    fees = state.hello["fees"]
    room = slots(state) - len(state.positions)
    coming = [s for s in symbols if s not in state.positions and state.close(s) is not None][:room if room > 0 else 0]
    if not coming:
        return []
    even = state.cash // len(coming)
    by_weight = (caps["max_weight_bps"] * state.equity) // makefun_bars.BPS
    slice_val = even if even < by_weight else by_weight
    min_notional = int(fees["min_notional_quote_units"])
    if slice_val == 0 or slice_val < min_notional:
        return []
    return [{"side": "buy", "symbol": symbol, "notional_quote_units": slice_val, "max_slippage_bps": MAX_SLIPPAGE_BPS} for symbol in coming]

def on_hello(state):
    global next_rebalance
    next_rebalance = max(LOOKBACK_BARS, state.warmup_bars)

def on_batch(state, batch):
    global entering, next_rebalance
    for symbol_info in state.hello["symbols"]:
        symbol = symbol_info["symbol"]
        closes = history.get(symbol, [])
        closes.append(state.close(symbol))
        history[symbol] = closes

    if entering is not None:
        orders = buys(state, entering)
        entering = None
        return orders

    if batch["seq"] < next_rebalance:
        return []

    next_rebalance = batch["seq"] + LOOKBACK_BARS
    want = target(state, batch["seq"])
    sells = [{"side": "sell", "symbol": symbol, "qty": p.qty, "max_slippage_bps": MAX_SLIPPAGE_BPS} for symbol, p in state.positions.items() if symbol not in want]
    
    if not sells:
        return buys(state, want)
    
    entering = want
    return sells

if __name__ == "__main__":
    makefun_bars.run(on_batch, on_hello=on_hello)
