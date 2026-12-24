"""Frontier Lab Sleeve (rule 41, 2026-12-24): eligibility, slot cap, sizing."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))

import frontier_lab_sleeve as fls
from position_sizing import equal_weights

FM = '10 Models, Software & Applications / Foundation models'
CFG = {'enabled': True, 'slots': 2, 'sub_layer': 'Foundation models',
       'entry_ai': 85, 'entry_growth': 70, 'exit_ai': 80, 'exit_growth': 60}


def row(ticker, layer=FM, ai=90.0, growth=75.0, total=58.0):
    return {'ticker': ticker, 'layer': layer, 'AI': ai, 'Growth': growth,
            'TOTAL': total}


def test_entry_requires_foundation_models_ai_and_growth():
    assert fls.meets_entry(row('ANT'), CFG)
    assert not fls.meets_entry(row('PLTR', layer='10 Models, Software & Applications'), CFG)
    assert not fls.meets_entry(row('ANT', ai=84.9), CFG)
    assert not fls.meets_entry(row('ANT', growth=69.9), CFG)
    assert fls.meets_entry(row('ANT', ai=85.0, growth=70.0), CFG)
    assert not fls.meets_entry(row('ANT', ai=None), CFG)
    assert not fls.meets_entry(row('ANT', growth=None), CFG)


def test_hold_band_is_wider_than_entry():
    held = row('ANT', ai=82.0, growth=65.0)
    assert not fls.meets_entry(held, CFG)
    assert fls.meets_hold(held, CFG)
    assert not fls.meets_hold(row('ANT', ai=79.9, growth=65.0), CFG)
    assert not fls.meets_hold(row('ANT', ai=82.0, growth=59.9), CFG)
    assert fls.meets_hold(row('ANT', ai=80.0, growth=60.0), CFG)


def test_two_slot_cap_ranks_ai_then_total():
    pool = [
        row('LOW', ai=86.0, total=90.0),
        row('MID', ai=90.0, total=50.0),
        row('HIGH', ai=90.0, total=70.0),
    ]
    picked = [r['ticker'] for r in fls.pick_entrants(pool, 2)]
    assert picked == ['HIGH', 'MID']
    assert fls.pick_entrants(pool, 0) == []


def test_equal_weights_26_and_27_sum_to_one():
    for n, approx in ((26, 100 / 26), (27, 100 / 27)):
        roster = [f'T{i:02d}' for i in range(n)]
        w = equal_weights(roster)
        assert len(w) == n
        assert sum(w.values()) == pytest.approx(1.0)
        assert all(v == pytest.approx(1.0 / n) for v in w.values())
        assert round(approx, 2) in (3.85, 3.70)


def test_defaults_are_off_so_missing_config_is_inert():
    assert fls.merged(None)['enabled'] is False
    assert fls.DEFAULTS['slots'] == 2


def test_ant_note_cites_dom_decision_and_hold_lift():
    note = fls.sleeve_note('ANT')
    assert '2026-12-24' in note and 'hold lifted' in note
    assert '2026-12-24' in fls.sleeve_note('OPENAI')
