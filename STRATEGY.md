# Strategy

Mean-reversion on BTC-quoted 15-minute candles of ETH, SOL and RAY.

## Observation

In the practice window the per-step close-to-close returns of each alt asset
quoted in BTC have negative lag-1 autocorrelation (ETH -0.13, SOL -0.18):
a step down tends to be followed by a partial bounce, and a step up by a
partial stall. BTC itself is the quote asset and cannot be traded for alpha.

## Decision rule

Per asset, maintain an exponential moving average (alpha = 0.3) of that
asset's per-step BTC-quoted returns, updated on every line.

- EMA <= -0.0015 (sustained recent weakness) and not held: buy 100% of
  holdings worth of that asset (protocol floors the spend; fills next open).
- EMA >= +0.0015 (sustained recent strength) and held: sell 100%.

Only one position is opened per asset; BTC (doing nothing) is the default
state, which also keeps the drawdown shallow since alts are only held after
down-moves, the statistically favorable entry.

## Determinism

No randomness, no wall clock, no history beyond per-asset EMAs and pending
order bookkeeping. Two runs over the same candles produce identical answers.

## Risk

Positions are entered only after negative moves (favorable entries) and the
0.3% round-trip fee is paid sparingly: trades happen only when the EMA
crosses a threshold, roughly a few times per asset per 288 steps.
