"""Frontier-lab IPO momentum exception (Dom, 2026-12-24).

Normally M2 needs 126 shared trading days and 50DMA % needs 60 valid
50-day-SMA comparisons. Recent IPOs therefore sit at the M2 default of 3
and a blank 50DMA % until those floors are met.

Dom approved skipping those floors for Anthropic (`ANT`) now, and for
OpenAI once it lists. Add OpenAI's ticker to `MOMENTUM_BYPASS_TICKERS` in
the IPO session; until then the set is ANT only.

A bypass name still needs `MIN_BYPASS_DAYS` trading days so a handful of
prints cannot set the rating. `apply_ratings.CONFLICTED` is unchanged:
automated runs still do not write ANT's subjective ratings.
"""
from __future__ import annotations

# ANT is listed. OpenAI is private as of 2026-12 (targeting 1H 2027); add
# its ticker here on IPO day so scheduled runs pick up the same exception.
MOMENTUM_BYPASS_TICKERS = frozenset({"ANT"})
MIN_BYPASS_DAYS = 10
