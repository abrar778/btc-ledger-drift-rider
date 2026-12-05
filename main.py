#!/usr/bin/env python3
"""BTC Ledger drift rider — deterministic line-protocol bot.

Protocol: read one JSON line per tick, answer exactly one JSON line
({"action": ...}) per input line, flushing stdout after each answer.

Strategy (ETH only):
- Buy 100% on ETH's first line ever seen (fill happens at next open).
- Hold while the 9-step return is >= -1.5%.
- Sell 100% when ETH's 9-step return (close vs close 9 lines ago of
  the same asset) falls below -1.5%.
- After such an exit, re-buy 100% when ETH's 4-step return rises
  above +1%.

No randomness, no wall clock — decisions depend only on the per-asset
close history (max 12 closes).
"""

import json
import sys
from collections import deque

DRAWDOWN_EXIT = -0.015  # 9-step return threshold to sell everything
REBOUND_ENTRY = 0.01    # 4-step return threshold to re-buy after exit
MAX_HISTORY = 12

history = {}          # asset -> deque of closes (max 12)
holding = False       # currently long ETH?
awaiting_rebuy = False  # after a drawdown exit, wait for a rebound
first_line = True     # trigger the initial 100% ETH buy

for raw in sys.stdin:
    raw = raw.strip()
    if not raw:
        sys.stdout.write('{"action":"hold"}\n')
        sys.stdout.flush()
        continue

    tick = json.loads(raw)
    asset = tick["asset"]
    close = float(tick["close"])

    dq = history.setdefault(asset, deque(maxlen=MAX_HISTORY))

    action = {"action": "hold"}

    if asset == "ETH":
        if first_line:
            # Buy 100% worth of ETH on its very first line.
            action = {"action": "buy", "pct": 100}
            holding = True
            first_line = False
        else:
            ret9 = close / dq[-9] - 1.0 if len(dq) >= 9 else None
            ret4 = close / dq[-4] - 1.0 if len(dq) >= 4 else None

            if holding and ret9 is not None and ret9 < DRAWDOWN_EXIT:
                # Deep 9-step drawdown: exit fully.
                action = {"action": "sell", "pct": 100}
                holding = False
                awaiting_rebuy = True
            elif (not holding and awaiting_rebuy
                  and ret4 is not None and ret4 > REBOUND_ENTRY):
                # Rebound confirmed: get back in fully.
                action = {"action": "buy", "pct": 100}
                holding = True
                awaiting_rebuy = False

    dq.append(close)

    sys.stdout.write(json.dumps(action) + "\n")
    sys.stdout.flush()
