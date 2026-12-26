# Result Report — Solana 1H Bar Paper Sprint

## Exact Check Command
```bash
node /srv/makefun-work/u-bryanphan-solana-1h-bar-paper-00ada55c.20261226T092124Z/kitdir/u-bryanphan-solana-1h-bar-paper-00ada55c-kit/cli/makefun.mjs grade-local --kit /srv/makefun-work/u-bryanphan-solana-1h-bar-paper-00ada55c.20261226T092124Z/kitdir/u-bryanphan-solana-1h-bar-paper-00ada55c-kit --bot /srv/makefun-work/u-bryanphan-solana-1h-bar-paper-00ada55c.20261226T092124Z/entry --worktree --driver process
```

## Exit Status
`0` (Success, guardrails met, L1 regrade reproduced byte for byte).

## Score / Pass Counts Printed
- **Status**: finished
- **Net PnL**: -268.226895 USDC (90% interval: -675.673355 USDC .. 102.448272 USDC)
- **Trading**: 19 trades over 7 symbols, win rate 54.55%, max drawdown 5.66%, exposure 59.86%, Sharpe -0.0596, 0 rejected orders.
- **Fees**: 54.586017 USDC (at 2x fees Net PnL: -321.441138 USDC).
- **Guardrails**: Met (trades ok, symbols ok, drawdown ok).
- **L1 Regrade**: Reproduced byte for byte.

## Alternatives Tested
1. **EMA Crossover Strategy (`main.py` draft)**: Used EMA(8) and EMA(21) crossover with tighter slippage bounds (100 bps). Resulted in 28 trades, win rate 11.76%, max drawdown 2.51%, Net PnL -173.04 USDC.
2. **Cross-Sectional Momentum Strategy (`main.py` revision)**: Used 24-bar lookback return ranking, holding top 3 assets and rebalancing every 24 bars with wide slippage tolerance (10,000 bps). Resulted in 19 trades, win rate 54.55%, max drawdown 5.66%, Net PnL -268.23 USDC.

## Selected Change
Shipped the cross-sectional momentum trading bot (`entry/main.py`) using Python 3.13 and the official `vendor/makefun_bars.py` shim, satisfying all deterministic execution and risk guardrail requirements.

## Remaining Limitation
The net PnL is negative on the dev dataset window due to transaction fees and slippage across a choppy price series, though it successfully passes all required competition guardrails and constraints.
