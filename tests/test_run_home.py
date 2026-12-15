"""Runs work in their own clone, but tickets, the halt flag and the sentinel's
memory exist once, in the main checkout (2026-12-14)."""
import importlib.util
import sys
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent.parent / "scripts"


def _load_from(folder, name, monkeypatch):
    """Import a script as if the whole project lived in `folder`."""
    (folder / "scripts").mkdir(parents=True, exist_ok=True)
    src = folder / "scripts" / f"{name}.py"
    src.write_text((SCRIPTS / f"{name}.py").read_text())
    monkeypatch.syspath_prepend(str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(f"probe_{name}", src)
    mod = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, mod)
    spec.loader.exec_module(mod)
    return mod


def test_home_is_the_folder_itself_unless_it_is_the_runs_clone():
    from run_home import home_of
    assert home_of(Path("/x/ai-stocks")) == Path("/x/ai-stocks")
    assert home_of(Path("/x/ai-stocks/.cache/run-checkout")) == Path("/x/ai-stocks")


def test_every_script_finds_the_one_private_folder(tmp_path, monkeypatch):
    home = (tmp_path / "ai-stocks").resolve()
    for folder in (home, home / ".cache" / "run-checkout"):
        for name in ("generate_trade_ticket", "executor_cron", "execute_ticket",
                     "reconcile_account"):
            mod = _load_from(folder, name, monkeypatch)
            assert mod.LIVE_DIR == home / "tracking" / "live", (folder, name)
        es = _load_from(folder, "earnings_sentinel", monkeypatch)
        assert es.STATE_PATH == home / "tracking" / "earnings-sentinel-state.json"
