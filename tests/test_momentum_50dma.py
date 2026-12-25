"""50DMA % stays blank under 60 valid SMA days, except the rule-40 IPO bypass."""
import datetime as dt

import pytest

from momentum_bypass import MIN_BYPASS_DAYS, MOMENTUM_BYPASS_TICKERS


def _deps():
    """pandas Series plus momentum_50dma (yfinance at import). deploy-site.yml
    installs neither, so those cases skip there and still run in PR CI."""
    pytest.importorskip("yfinance")
    pd = pytest.importorskip("pandas")
    import momentum_50dma as dma
    return pd, dma


def _series(values, start="2026-11-19"):
    pd, _ = _deps()
    idx = pd.bdate_range(start, periods=len(values))
    return pd.Series(values, index=idx, dtype=float)


def _uptrend(n, start=100.0, step=1.0):
    return [start + i * step for i in range(n)]


def test_a_recent_ipo_without_the_bypass_stays_blank_under_sixty_valid_days():
    _, dma = _deps()
    close = _series(_uptrend(25))
    assert dma.pct_from_closes("NEWIPO", close) is None
    assert dma.pct_days_above_50dma(
        "NEWIPO", close=close, last=dt.date.today()) is None


def test_bypass_ticker_under_ten_days_stays_blank():
    _, dma = _deps()
    close = _series(_uptrend(MIN_BYPASS_DAYS - 1))
    assert dma.pct_from_closes("ANT", close) is None


def test_bypass_ticker_uses_the_expanding_mean_proxy():
    pd, dma = _deps()
    # Day 1 high, then a slide: most later closes sit below the expanding mean.
    values = [100.0, 90.0, 80.0, 70.0, 60.0, 55.0, 50.0, 48.0, 47.0, 46.0, 45.0]
    close = _series(values)
    expanding = close.expanding().mean()
    want = round(float((close > expanding).iloc[1:].mean()) * 100, 1)
    assert dma.expanding_mean_pct(close) == want
    assert dma.pct_from_closes("ANT", close) == want
    assert want < 50


def test_bypass_uptrend_proxy_is_a_high_share_above_the_expanding_mean():
    _, dma = _deps()
    close = _series(_uptrend(25, start=97.17, step=2.4))
    pct = dma.pct_from_closes("ANT", close)
    assert pct is not None and pct >= 85


def test_bypass_ticker_with_a_full_50dma_window_uses_the_standard_metric():
    _, dma = _deps()
    close = _series(_uptrend(120, start=50.0, step=0.5))
    sma = close.rolling(dma.SMA).mean()
    valid = (close > sma)[sma.notna()].tail(dma.WINDOW)
    assert len(valid) >= dma.MIN_DAYS
    want = round(float(valid.mean()) * 100, 1)
    assert dma.pct_from_closes("ANT", close) == want
    assert dma.pct_from_closes("NVDA", close) == want


def test_non_bypass_partial_window_of_sixty_valid_days_is_used():
    # 50-day SMA first prints on day 50; 60 valid comparisons need 109 closes.
    _, dma = _deps()
    close = _series(_uptrend(109))
    sma = close.rolling(dma.SMA).mean()
    valid = (close > sma)[sma.notna()].tail(dma.WINDOW)
    assert len(valid) == dma.MIN_DAYS
    want = round(float(valid.mean()) * 100, 1)
    assert dma.pct_from_closes("NEWIPO", close) == want


def test_stale_bypass_series_is_left_blank():
    _, dma = _deps()
    close = _series(_uptrend(25))
    stale = dt.date.today() - dt.timedelta(days=dma.MAX_STALE_DAYS + 1)
    assert dma.pct_days_above_50dma("ANT", close=close, last=stale) is None


def test_ant_is_on_the_bypass_set():
    assert "ANT" in MOMENTUM_BYPASS_TICKERS
