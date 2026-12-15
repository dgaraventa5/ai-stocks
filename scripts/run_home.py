"""Where this Mac's private, uncommitted state lives.

Scheduled runs work in their own clone (`.cache/run-checkout`, see
scheduled_run.py). Trade tickets, the halt flag and the earnings sentinel's
memory must exist exactly once, in the main checkout, whichever copy of a
script is running.
"""
from __future__ import annotations

from pathlib import Path

RUN_FOLDER_REL = Path(".cache") / "run-checkout"


def home_of(root: Path) -> Path:
    """The main checkout, whether `root` is it or the runs' clone inside it."""
    return root.parent.parent if root.parts[-2:] == RUN_FOLDER_REL.parts else root
