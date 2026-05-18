"""
Generator entrypoint: seed historical events on first run, then stream live.

State is tracked in /app/data/state.json so a container restart does not
re-seed the history (which would duplicate events on a re-run).
"""

from __future__ import annotations

import json
import logging
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from . import live_stream, seed_history

log = logging.getLogger(__name__)

STATE_PATH = Path("/app/data/state.json")


def _load_state() -> dict:
    if STATE_PATH.exists():
        try:
            return json.loads(STATE_PATH.read_text())
        except Exception:
            return {}
    return {}


def _save_state(state: dict) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, indent=2))


def main() -> int:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [main] %(message)s",
    )

    state = _load_state()
    if state.get("seeded"):
        log.info("History already seeded at %s - skipping seed step",
                 state.get("seeded_at"))
    else:
        log.info("Running historical seed (one-time)")
        try:
            seed_history.run()
            state["seeded"] = True
            state["seeded_at"] = datetime.now(timezone.utc).isoformat()
            state["seed_hours"] = int(os.environ.get("SEED_HOURS", "72"))
            _save_state(state)
            log.info("Seed marked complete")
        except Exception as e:
            log.error("Seed failed: %s", e, exc_info=True)
            return 1

    log.info("Switching to live stream")
    live_stream.run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
