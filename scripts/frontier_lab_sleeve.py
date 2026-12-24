"""Frontier Lab Sleeve (CLAUDE.md rule 41, Dom 2026-12-24).

Foundation-model labs (Watchlist sub-layer "Foundation models") can sit in
the book beside the Top 25. They enter on AI Thesis and Growth floors, hold
through a lower band, ignore rank-based exit clocks while those floors hold,
and share equal weight with the rest of the roster. Pure functions: no
workbook I/O, no network.
"""
from __future__ import annotations

DEFAULTS = {
    'enabled': False,
    'slots': 2,
    'sub_layer': 'Foundation models',
    'entry_ai': 85.0,
    'entry_growth': 70.0,
    'exit_ai': 80.0,
    'exit_growth': 60.0,
}

ANT_NOTE = (
    "Frontier Lab Sleeve (Dom 2026-12-24): extra slot beside the Top 25; "
    "2027-03-15 entry hold lifted so ANT enters now."
)
SLEEVE_NOTE = (
    "Frontier Lab Sleeve (Dom 2026-12-24): extra slot beside the Top 25."
)


def merged(cfg: dict | None) -> dict:
    """Sleeve params with defaults filled in. Missing config stays disabled."""
    return {**DEFAULTS, **(cfg or {})}


def is_foundation_model(layer, sub_layer: str = DEFAULTS['sub_layer']) -> bool:
    """True when the Watchlist Layer string names the foundation-model sub-layer."""
    return bool(layer) and str(sub_layer).lower() in str(layer).lower()


def _num(row: dict, key: str) -> float | None:
    v = row.get(key)
    if v is None:
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def meets_entry(row: dict, cfg: dict | None = None) -> bool:
    """Entry floor: foundation-model sub-layer, AI >= 85, Growth >= 70.
    A missing score fails closed."""
    c = merged(cfg)
    ai, growth = _num(row, 'AI'), _num(row, 'Growth')
    return (is_foundation_model(row.get('layer'), c['sub_layer'])
            and ai is not None and growth is not None
            and ai >= float(c['entry_ai'])
            and growth >= float(c['entry_growth']))


def meets_hold(row: dict, cfg: dict | None = None) -> bool:
    """Hold floor: foundation-model sub-layer, AI >= 80, Growth >= 60.
    A missing score fails closed."""
    c = merged(cfg)
    ai, growth = _num(row, 'AI'), _num(row, 'Growth')
    return (is_foundation_model(row.get('layer'), c['sub_layer'])
            and ai is not None and growth is not None
            and ai >= float(c['exit_ai'])
            and growth >= float(c['exit_growth']))


def rank_key(row: dict) -> tuple:
    """If more names qualify than slots, AI Score desc, then Total Score desc."""
    return (-(row.get('AI') or 0), -(row.get('TOTAL') or 0), row.get('ticker') or '')


def extra_holders(include: list[str], info: dict, keeps, cfg: dict | None = None) -> list[str]:
    """Sleeve names currently held outside the Top-25 keep rule."""
    c = merged(cfg)
    return [t for t in include
            if t in info
            and is_foundation_model(info[t].get('layer'), c['sub_layer'])
            and not keeps(t)]


def pick_entrants(rows: list[dict], slots_left: int) -> list[dict]:
    """Highest AI, then Total, up to the remaining sleeve slots."""
    if slots_left <= 0:
        return []
    return sorted(rows, key=rank_key)[:slots_left]


def sleeve_note(ticker: str) -> str:
    return ANT_NOTE if ticker == 'ANT' else SLEEVE_NOTE
