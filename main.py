#!/usr/bin/env python3
"""BTC Tomorrow: Sharpest Price Call Wins (v2 — the fade, not the squeeze).

A small program that writes tomorrow's BTC call to /output/entry.txt.

The call is derived, not pasted, from a researched market snapshot taken
2026-12-08 ~19:00 UTC (9 Dec ~02:00 WIB) and refreshed by the reviser at
~19:14 UTC: the weekend bounce has stalled
under its own ceiling, and tomorrow brings the one event that can break it
either way — the Fed decision. The program turns that snapshot into one
committed two-sentence thesis: a direction, a price target, the single key
catalyst, and an exact invalidation level where the call is dead.

Snapshot (Binance BTC/USDT via Finnhub, cross-checked CoinGecko/CoinDesk):
  - spot now:            $47,563   (8 Dec 19:14 UTC, CoinGecko;
                         Kraken $47,511, Coinbase $47,544 — cluster agrees)
  - 8 Dec range:         $46,191 - $48,168  (bounce stalled under the ceiling)
  - fresh check 19:14 UTC: 24h high $48,078 still below the $48,168
                         ceiling — the stall holds, fade thesis unchanged
  - 7 Dec close:         $47,428   (open $46,428, high $48,767, low $45,868)
  - 6 Dec close:         $46,429
  - 5 Dec intraday low:  $40,833   (Saturday capitulation low)
  - Fed decision:        Wed 9 Dec 19:00 UTC — futures price ~95% chance of
                         a 25bp HIKE to 4.00-4.25% (not a cut), dots in focus
  - ETF flows:           +$214M net Mon 7 Dec (first inflow in 4 sessions,
                         FBTC +$340M) — but IBIT -$120M, December still
                         -$1.2B cumulative, November -$6.2B: rotation,
                         not fresh demand
  - Sentiment:           Fear & Greed 7 (Extreme Fear); options imply
                         $38,848-$50,512 into Friday's post-Fed/CPI expiry;
                         puts 20% below spot carry 32 vol points over calls

Thesis in one line: the squeeze is out of fuel — three days of trying has
not cleared $48,168, the Fed is expected to HIKE tomorrow, and a hawkish
hike with hawkish dots sends the dead-cat bounce back down toward $45,000.
"""

import os
import sys

# ---------------------------------------------------------------------------
# Researched market snapshot (8 Dec 2026, ~19:00 UTC; spot refreshed
# by the reviser at ~19:14 UTC from CoinGecko, cross-checked Kraken/Coinbase).
# ---------------------------------------------------------------------------
SNAPSHOT = {
    "spot": 47563,          # BTC/USD, CoinGecko, 2026-12-08 19:14 UTC
                            # (Kraken $47,511, Coinbase $47,544 — cluster agrees)
    "high_dec8": 48168,     # ceiling the bounce could not clear, 8 Dec
    "low_dec8": 46191,      # 8 Dec low
    "close_dec7": 47428,    # daily close 7 Dec
    "low_dec7": 45868,      # daily low 7 Dec
    "low_dec5": 40833,      # capitulation low, Saturday 5 Dec
    "round_levels": [50000, 48000, 46000, 45000, 44000, 43000, 41000],
}

TARGET_MIN_DROP = 0.05    # target must sit at least 5% below spot
INVALIDATION_ROUND = 100   # invalidation rounds up to the nearest $100


def pick_target(spot, levels, min_drop):
    """First major round level at least min_drop below spot.

    $46,000 is inside the Dec-8 range, so it is no target at all; the next
    magnet with real distance is $45,000, just under the Dec-7 low — the
    level the bounce defended all week and the first stop on a Fed fade.
    """
    floor = spot * (1 - min_drop)
    for level in levels:
        if level <= floor:
            return level
    return levels[-1]


def pick_invalidation(high_dec8, step):
    """Just above the Dec-8 high: clearing it breaks the ceiling."""
    return ((high_dec8 // step) + 1) * step


def stall_depth(snapshot):
    """How far the bounce has retraced from its own ceiling."""
    return (snapshot["high_dec8"] - snapshot["spot"]) / snapshot["high_dec8"]


def render_call(snapshot):
    """Build the two-sentence call from the derived levels."""
    spot = snapshot["spot"]
    target = pick_target(spot, snapshot["round_levels"], TARGET_MIN_DROP)
    invalidation = pick_invalidation(snapshot["high_dec8"], INVALIDATION_ROUND)
    ceiling = snapshot["high_dec8"]
    stall = stall_depth(snapshot)

    sentence_one = (
        f"Tomorrow BTC fades to ${target:,} as the Fed's expected 25bp "
        f"hike to 4.25% lands with hawkish dots and the ${ceiling:,} "
        f"ceiling caps the dead-cat bounce."
    )
    sentence_two = (
        f"The call is dead on an hourly close above ${invalidation:,} "
        f"\u2014 that breaks the ceiling and reopens $50,000."
    )
    call = f"{sentence_one} {sentence_two}"

    # Gate the call the same way the house gate does: 1-400 chars, UTF-8.
    assert 1 <= len(call) <= 400, f"call is {len(call)} chars, outside 1-400"
    assert call.strip(), "call is blank"
    return call, {
        "spot": spot,
        "target": target,
        "invalidation": invalidation,
        "ceiling": ceiling,
        "stall_pct": round(stall * 100, 2),
    }


def main():
    call, derived = render_call(SNAPSHOT)
    out_dir = "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(call)
    print(f"spot ${derived['spot']:,} (ceiling ${derived['ceiling']:,}, "
          f"stall {derived['stall_pct']}%) -> target ${derived['target']:,}, "
          f"invalidation ${derived['invalidation']:,}")
    print(f"wrote {out_path} ({len(call)} chars)")
    print(call)
    return 0


if __name__ == "__main__":
    sys.exit(main())
