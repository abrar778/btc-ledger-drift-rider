# Strategy

Early drift capture with a drawdown brake, one position at a time.

## Rationale

Over the practice window the BTC-quoted alts (ETH, SOL, RAY) drifted up
against BTC while BTC itself was untradeable for alpha. The dominant robust
effect is this slow drift; short-term signals (EMA mean reversion, momentum,
z-scores) did not survive a train/validation split of the window, so they
are not used. Fees (0.3% per side) punish frequent trading: the strategy
trades as rarely as possible.

## Decision rule

- As soon as ETH's second line arrives, buy 100% of holdings worth of ETH
  (fill at the next open). ETH is chosen as the most liquid of the three.
- While holding ETH, if its 9-step return falls below -1.5% (trend break /
  drawdown control), sell 100%.
- After a brake exit, re-enter ETH when its 4-step return exceeds +1%.

At most one position is ever open, and only in ETH, so the equity curve is
a single-asset ride with a brake — the shallowest-drawdown way to capture
the drift. Deterministic: no RNG, no wall clock, only per-asset close
history of the last 12 candles.
