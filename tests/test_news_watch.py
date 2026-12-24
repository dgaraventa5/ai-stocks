"""Offline tests for scripts/news_watch.py (the daily-watch news feed).

Regression for the 2026-10-29 → 11-11 miss: a holding's front-page story
never reached the news-log because the search returned last year's
same-date pages and the run read "nothing dated" as quiet. Headlines here
are fictional stand-ins of the same shape.
"""
import datetime as dt
import sys
import urllib.parse
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

import news_watch as nw  # noqa: E402

D = dt.date


def rss(*items):
    body = "".join(
        f"<item><title>{t}</title><link>https://news.example/{n}</link>"
        + (f"<pubDate>{p}</pubDate>" if p else "")
        + f"<source url='https://pub.example'>{s}</source></item>"
        for n, (t, p, s) in enumerate(items))
    return f"<?xml version='1.0'?><rss><channel><title>x</title>{body}</channel></rss>"


# The real failure in miniature: one in-window story, and the year-earlier
# same-date SEO page that the old search returned instead.
MISS_DAY = rss(
    ("Chipmaker's chief seen as target of foreign spy plot - Wire",
     "Thu, 29 Oct 2026 14:05:00 GMT", "Wire"),
    ("Why ChipCo stock is up today", "Tue, 28 Oct 2025 18:00:00 GMT", "SEO Farm"),
    ("ChipCo stock news today", None, "Evergreen"),
)


def test_regression_in_window_story_is_kept_and_hinted_stale_pages_dropped():
    items = nw.in_window(nw.parse_feed(MISS_DAY), D(2026, 10, 29), D(2026, 10, 29))
    assert [i["title"][:20] for i in items] == ["Chipmaker's chief se"]
    assert items[0]["hint"] is True
    assert items[0]["date"] == "2026-10-29"


def test_window_uses_eastern_date():
    # 02:30 GMT on 10-30 is still 10-29 in New York.
    feed = rss(("Late story", "Fri, 30 Oct 2026 02:30:00 GMT", "Wire"))
    assert nw.in_window(nw.parse_feed(feed), D(2026, 10, 29), D(2026, 10, 29))
    assert not nw.in_window(nw.parse_feed(feed), D(2026, 10, 30), D(2026, 10, 30))


def test_undated_and_unparseable_dates_are_dropped():
    feed = rss(("No date", None, "A"), ("Bad date", "not a date", "B"))
    assert nw.in_window(nw.parse_feed(feed), D(2026, 1, 1), D(2030, 1, 1)) == []


def test_newest_first():
    feed = rss(("older", "Thu, 29 Oct 2026 10:00:00 GMT", "A"),
               ("newer", "Thu, 29 Oct 2026 20:00:00 GMT", "B"))
    items = nw.in_window(nw.parse_feed(feed), D(2026, 10, 29), D(2026, 10, 29))
    assert [i["title"] for i in items] == ["newer", "older"]


@pytest.mark.parametrize("text", ["<html><body>Before you continue</body></html>",
                                  "not xml at all", "<rss></rss>"])
def test_non_rss_reply_is_a_failure_not_an_empty_feed(text):
    with pytest.raises(ValueError):
        nw.parse_feed(text)


@pytest.mark.parametrize("company,ticker,want", [
    ("NVIDIA Corporation", "NVDA", "NVIDIA"),
    ("Vertiv Holdings", "VRT", "Vertiv"),
    ("Comfort Systems USA", "FIX", "Comfort Systems USA"),
    ("Taiwan Semiconductor Manufacturing Co., Ltd.", "TSM",
     "Taiwan Semiconductor Manufacturing"),
    ("", "XYZ", "XYZ"),
    (None, "XYZ", "XYZ"),
])
def test_query_name_drops_legal_forms(company, ticker, want):
    assert nw.query_name(company, ticker) == want


def test_feed_url_quotes_the_name_and_pads_the_window():
    url = nw.feed_url("Vertiv", D(2026, 10, 29), D(2026, 10, 30))
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["q"][0]
    assert q == '"Vertiv" after:2026-10-28 before:2026-10-31'
    # no calendar-date words: those matched last year's same-date pages
    assert "October" not in q


@pytest.mark.parametrize("title,hint", [
    ("ChipCo CEO resigns after board probe", True),
    ("Regulators open antitrust investigation into ChipCo deal", True),
    ("ChipCo to acquire SoftCo for $12B", True),
    ("ChipCo cuts guidance for fourth quarter", True),
    ("ChipCo shares rise 3% in morning trade", False),
    ("Analyst raises ChipCo price target", False),
])
def test_material_hints(title, hint):
    assert bool(nw.MATERIAL_HINTS.search(title)) is hint


def test_verdict_blocked_and_thin():
    assert nw.verdict(25, 0, 3) == {"blocked": False, "thin": False}
    assert nw.verdict(25, 6, 0)["blocked"]            # 24% failed
    assert not nw.verdict(25, 5, 0)["blocked"]        # exactly 20% is allowed
    assert nw.verdict(25, 0, 13)["thin"]              # 13 of 25 empty
    assert not nw.verdict(25, 0, 12)["thin"]
    assert nw.verdict(0, 0, 0)["blocked"]             # nothing looked up
    assert not nw.verdict(4, 4, 0)["thin"]            # all failed: blocked, not thin


def test_run_counts_failures_and_empties_and_never_sleeps_after_last():
    feeds = {"Alpha": MISS_DAY,
             "Beta": rss(("old", "Mon, 01 Jan 2024 00:00:00 GMT", "A"))}
    sleeps = []

    def fetch(url):
        q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)["q"][0]
        name = q.split('"')[1]
        if name == "Gamma":
            raise OSError("timed out")
        return feeds[name]

    r = nw.run(["AAA", "BBB", "CCC"], D(2026, 10, 29), D(2026, 10, 29),
               {"AAA": "Alpha Inc.", "BBB": "Beta Corp", "CCC": "Gamma Ltd"},
               fetch=fetch, sleep=sleeps.append)
    assert [n["ticker"] for n in r["names"]] == ["AAA", "BBB"]
    assert r["names"][0]["count"] == 1 and r["names"][0]["hinted"] == 1
    assert r["empty"] == ["BBB"]
    assert [f["ticker"] for f in r["failed"]] == ["CCC"]
    assert r["blocked"]                                # 1 of 3 failed > 20%
    assert len(sleeps) == 2


def test_main_exits_nonzero_when_thin(monkeypatch, tmp_path, capsys):
    monkeypatch.setattr(nw, "_companies", lambda: {"AAA": "Alpha"})
    monkeypatch.setattr(nw, "_fetch", lambda url: rss())
    monkeypatch.setattr(nw.time, "sleep", lambda s: None)
    out = tmp_path / "news.json"
    code = nw.main(["--tickers", "AAA", "--from", "2026-10-29", "--to",
                    "2026-10-29", "--out", str(out)])
    assert code == 1
    assert "do not report this window as quiet" in capsys.readouterr().err
    assert out.exists()


def test_main_exits_zero_on_a_normal_window(monkeypatch, tmp_path):
    monkeypatch.setattr(nw, "_companies", lambda: {"AAA": "Alpha"})
    monkeypatch.setattr(nw, "_fetch", lambda url: MISS_DAY)
    monkeypatch.setattr(nw.time, "sleep", lambda s: None)
    assert nw.main(["--tickers", "AAA", "--from", "2026-10-29", "--to",
                    "2026-10-29", "--out", str(tmp_path / "n.json")]) == 0


# ── Google 503/429 → Bing ∪ Yahoo (cloud-host fallback) ─────────────────────

BING_ITEM = """<?xml version='1.0'?>
<rss xmlns:News="https://www.bing.com/news/search?q=Alpha&amp;format=rss">
<channel><title>Alpha - BingNews</title>
<item>
  <title>Chipmaker's chief seen as target of foreign spy plot</title>
  <link>http://www.bing.com/news/apiclick.aspx?ref=FexRss&amp;url=https%3a%2f%2fwww.reuters.com%2fworld%2fchip-spy&amp;c=1</link>
  <pubDate>Thu, 29 Oct 2026 14:05:00 GMT</pubDate>
  <News:Source>Reuters</News:Source>
</item>
<item>
  <title>Alpha wins a cloud contract</title>
  <link>http://www.bing.com/news/apiclick.aspx?ref=FexRss&amp;url=https%3a%2f%2fwww.example.com%2falpha-deal&amp;c=2</link>
  <pubDate>Thu, 29 Oct 2026 16:00:00 GMT</pubDate>
</item>
</channel></rss>"""

YAHOO_ITEM = """<?xml version='1.0'?>
<rss><channel><title>Yahoo! Finance: AAA News</title>
<item>
  <title>Chipmaker's chief seen as target of foreign spy plot</title>
  <link>https://www.reuters.com/world/chip-spy?.tsrc=rss</link>
  <pubDate>Thu, 29 Oct 2026 14:05:00 GMT</pubDate>
</item>
<item>
  <title>Alpha files an 8-K on the contract</title>
  <link>https://finance.yahoo.com/news/alpha-8k?.tsrc=rss</link>
  <pubDate>Thu, 29 Oct 2026 18:00:00 GMT</pubDate>
</item>
</channel></rss>"""


def _http_error(url, code):
    import urllib.error
    raise urllib.error.HTTPError(url, code, "blocked", hdrs=None, fp=None)


def test_bing_url_strips_google_date_operators():
    url = nw.bing_feed_url('"Alpha" after:2026-10-28 before:2026-10-31')
    q = urllib.parse.parse_qs(urllib.parse.urlparse(url).query)
    assert q["q"] == ['"Alpha"']
    assert q["format"] == ["rss"]
    assert "after:" not in url and "before:" not in url


def test_bing_apiclick_url_is_unwrapped_and_source_parsed():
    items = nw.parse_feed(BING_ITEM)
    assert items[0]["link"] == "https://www.reuters.com/world/chip-spy"
    assert items[0]["source"] == "Reuters"
    # no News:Source → hostname of the unwrapped publisher URL
    assert items[1]["link"] == "https://www.example.com/alpha-deal"
    assert items[1]["source"] == "example.com"


def test_yahoo_item_without_source_falls_back_to_hostname():
    items = nw.parse_feed(YAHOO_ITEM)
    assert items[1]["source"] == "finance.yahoo.com"


def test_dedupe_collapses_bing_yahoo_union_of_the_same_story():
    union = nw.dedupe_items(nw.parse_feed(BING_ITEM) + nw.parse_feed(YAHOO_ITEM))
    titles = [i["title"] for i in union]
    assert titles.count("Chipmaker's chief seen as target of foreign spy plot") == 1
    assert "Alpha wins a cloud contract" in titles
    assert "Alpha files an 8-K on the contract" in titles
    assert len(union) == 3
    # same headline, different URLs: keep both
    twins = nw.dedupe_items([
        {"title": "Same headline", "link": "https://a.example/one", "source": "A"},
        {"title": "Same headline", "link": "https://b.example/two", "source": "B"},
    ])
    assert len(twins) == 2


@pytest.mark.parametrize("code", [503, 429])
def test_google_503_or_429_falls_back_to_bing_and_yahoo(code):
    seen = []

    def fetch(url):
        seen.append(url)
        if "news.google.com" in url:
            _http_error(url, code)
        if "bing.com" in url:
            return BING_ITEM
        if "finance.yahoo.com" in url:
            return YAHOO_ITEM
        raise AssertionError(url)

    raw, meta = nw.load_feed("AAA", "Alpha", D(2026, 10, 29), D(2026, 10, 29), fetch)
    items = nw.in_window(raw, D(2026, 10, 29), D(2026, 10, 29))
    assert meta["feed"] == "fallback"
    assert any("news.google.com" in u for u in seen)
    assert any("bing.com" in u for u in seen)
    assert any("finance.yahoo.com" in u for u in seen)
    assert {i["title"] for i in items} == {
        "Chipmaker's chief seen as target of foreign spy plot",
        "Alpha wins a cloud contract",
        "Alpha files an 8-K on the contract",
    }


def test_non_fallback_google_error_does_not_call_bing_or_yahoo():
    seen = []

    def fetch(url):
        seen.append(url)
        raise OSError("timed out")

    with pytest.raises(OSError):
        nw.load_feed("AAA", "Alpha", D(2026, 10, 29), D(2026, 10, 29), fetch)
    assert seen == [nw.feed_url("Alpha", D(2026, 10, 29), D(2026, 10, 29))]


@pytest.mark.parametrize("bing, yahoo", [
    ("empty", 503),
    (503, "empty"),
])
def test_partial_fallback_success_is_empty_not_failed(bing, yahoo):
    empty = "<?xml version='1.0'?><rss><channel><title>x</title></channel></rss>"

    def fetch(url):
        if "news.google.com" in url:
            _http_error(url, 503)
        which = bing if "bing.com" in url else yahoo
        if which == "empty":
            return empty
        _http_error(url, which)

    items, meta = nw.load_feed("AAA", "Alpha", D(2026, 10, 29), D(2026, 10, 29), fetch)
    assert items == []
    assert meta["feed"] == "fallback" and meta["fallback_failed"]


def test_both_fallback_feeds_failing_is_a_failed_lookup():
    def fetch(url):
        _http_error(url, 503)

    with pytest.raises(Exception):
        nw.load_feed("AAA", "Alpha", D(2026, 10, 29), D(2026, 10, 29), fetch)


def test_run_uses_fallback_so_a_cloud_503_is_not_thin_or_blocked():
    def fetch(url):
        if "news.google.com" in url:
            _http_error(url, 503)
        if "bing.com" in url:
            return BING_ITEM
        return YAHOO_ITEM

    r = nw.run(["AAA", "BBB"], D(2026, 10, 29), D(2026, 10, 29),
               {"AAA": "Alpha Inc.", "BBB": "Beta Corp"},
               fetch=fetch, sleep=lambda s: None)
    assert r["failed"] == [] and r["empty"] == []
    assert r["blocked"] is False and r["thin"] is False
    assert all(n["count"] >= 1 for n in r["names"])
    assert all(n["feed"] == "fallback" for n in r["names"])


def test_empty_link_is_not_a_canonical_key():
    assert nw.canonical_link("") == ""
    assert nw.canonical_link("not a url") == ""


def test_canonical_link_keeps_id_and_drops_tracking_params():
    assert nw.canonical_link("https://news.example/story?id=42&utm_source=rss") \
        == "https://news.example/story?id=42"
    twins = nw.dedupe_items([
        {"title": "One", "link": "https://news.example/story?id=1", "source": "A"},
        {"title": "Two", "link": "https://news.example/story?id=2", "source": "A"},
    ])
    assert len(twins) == 2


def test_linkless_items_dedupe_by_title_instead_of_collapsing():
    items = nw.dedupe_items([
        {"title": "Alpha wins", "link": "", "source": "A"},
        {"title": "Beta files", "link": "", "source": "B"},
        {"title": "Alpha wins", "link": "", "source": "C"},
    ])
    assert [i["title"] for i in items] == ["Alpha wins", "Beta files"]


def test_partial_fallback_is_named_on_the_ticker_row():
    empty = "<?xml version='1.0'?><rss><channel><title>x</title></channel></rss>"

    def fetch(url):
        if "news.google.com" in url:
            _http_error(url, 503)
        if "bing.com" in url:
            return BING_ITEM
        _http_error(url, 503)

    r = nw.run(["AAA"], D(2026, 10, 29), D(2026, 10, 29),
               {"AAA": "Alpha Inc."}, fetch=fetch, sleep=lambda s: None)
    assert r["names"][0]["feed"] == "fallback"
    assert r["names"][0]["fallback_failed"] == ["yahoo"]
