#!/usr/bin/env python3
"""BTC Ledger entry: multi-asset mean-reversion with adaptive threshold.

Protocol (agent-fun/btc-ledger/v1): one JSON candle line per asset (ETH, SOL, RAY)
in, one decision line out, quoted in BTC (pBTC per whole unit).

Strategy: each asset's close-to-close return in BTC terms mean-reverts
(negative lag-1 autocorrelation in the practice window). Maintain an EMA of
recent returns per asset; a strongly negative EMA -> buy that asset (expect a
bounce); a strongly positive EMA -> sell. Trade only the single best-signal
asset; stay in BTC otherwise. Deterministic: no RNG, no wall clock.
"""
import json
import sys

ALPHA = 0.3          # EMA speed on per-step returns
BUY_TH = -0.0015     # EMA below this -> expect bounce -> buy
SELL_TH = 0.0015     # EMA above this -> expect stall -> sell
MIN_PCT = 20
STEP_MS = 15 * 60_000


def out(obj):
    sys.stdout.write(json.dumps(obj, separators=(',', ':')) + "\n")
    sys.stdout.flush()


def main():
    ema = {}        # asset -> EMA of returns
    prev = {}       # asset -> last close (int pBTC)
    held = {}       # asset -> bool (own bookkeeping; may drift from replay)
    pending = {}    # asset -> ('buy'|'sell', t)
    for raw in sys.stdin:
        raw = raw.strip()
        if not raw:
            out({"action": "hold"})
            continue
        try:
            line = json.loads(raw)
        except Exception:
            out({"action": "hold"})
            continue
        a = line.get("asset", "")
        try:
            c = int(line.get("close", "0"))
        except Exception:
            c = 0
        if a in prev and prev[a] > 0:
            r = c / prev[a] - 1.0
            e = ema.get(a, 0.0)
            ema[a] = e + ALPHA * (r - e)
        prev[a] = c

        t = line.get("t", 0)
        act = "hold"
        e = ema.get(a, 0.0)
        if a in pending:
            side, pt = pending[a]
            if t == pt + STEP_MS:
                # order filled (or was rejected) either way: clear it
                if side == "buy":
                    held[a] = True
                else:
                    held[a] = False
                del pending[a]
            else:
                del pending[a]  # no_candle: rejected

        if e <= BUY_TH and not held.get(a, False) and a not in pending:
            act = "buy"
            pending[a] = ("buy", t)
        elif e >= SELL_TH and held.get(a, False) and a not in pending:
            act = "sell"
            pending[a] = ("sell", t)
        out({"action": act, "pct": 100} if act != "hold" else {"action": "hold"})


if __name__ == "__main__":
    main()
