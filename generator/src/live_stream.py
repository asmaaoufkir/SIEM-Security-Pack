"""
Live event stream - runs forever, producing events at the current wall-clock
time. Maintains the same shape as the seed (business-hour curve + occasional
attack scenarios).
"""

from __future__ import annotations

import logging
import os
import random
import time
from datetime import datetime, timezone

from .events import auth_event, nginx_event, paloalto_event, windows_event
from .scenarios import (
    firewall_threat_burst,
    hour_of_day_load,
    ssh_brute_force,
    suspicious_powershell,
    web_scanner_sweep,
    windows_failed_logon_spray,
)
from .sender import LogstashSender

log = logging.getLogger(__name__)

# How often to trigger a "real" attack scenario (seconds)
SCENARIO_MIN_INTERVAL = 300
SCENARIO_MAX_INTERVAL = 900


def _emit_normal_tick(sender: LogstashSender, rate: float) -> None:
    """Emit a handful of normal events. Called every second."""
    now = datetime.now(timezone.utc)
    load = hour_of_day_load(now.hour)

    # Number of events this second, scaled by rate and time-of-day
    # rate=2.0 + business-hour load => ~2 events/sec average
    n = max(1, int(rate * load * random.uniform(0.5, 1.5)))
    for _ in range(n):
        choice = random.choices(
            ["nginx", "panw", "win", "auth"],
            weights=[50, 25, 15, 10],
        )[0]
        if choice == "nginx":
            sender.send_one(nginx_event(now))
        elif choice == "panw":
            sender.send_one(paloalto_event(now))
        elif choice == "win":
            eid = random.choices(
                ["4624", "4634", "4688", "4672"],
                weights=[40, 30, 25, 5],
            )[0]
            sender.send_one(windows_event(now, event_id=eid))
        else:
            sender.send_one(auth_event(
                now, success=random.random() > 0.15, attacker=False
            ))


def _emit_scenario(sender: LogstashSender) -> None:
    """Pick and emit a random attack scenario at current time."""
    now = datetime.now(timezone.utc)
    choice = random.choices(
        ["ssh_brute", "web_scan", "win_spray", "ps_susp", "panw_threat"],
        weights=[35, 25, 15, 10, 15],
    )[0]
    log.info("Live scenario: %s", choice)

    if choice == "ssh_brute":
        events = list(ssh_brute_force(
            now, duration_min=random.randint(3, 10),
            intensity=random.randint(30, 80),
        ))
    elif choice == "web_scan":
        events = list(web_scanner_sweep(now, duration_min=random.randint(3, 8)))
    elif choice == "win_spray":
        events = list(windows_failed_logon_spray(now, duration_min=random.randint(3, 10)))
    elif choice == "ps_susp":
        events = list(suspicious_powershell(now))
    else:
        events = list(firewall_threat_burst(now, duration_min=random.randint(3, 8)))

    # Send all events with their (recent) timestamps
    for ev in events:
        sender.send_one(ev)


def run() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [stream] %(message)s",
    )
    rate = float(os.environ.get("STREAM_RATE", "2.0"))
    host = os.environ.get("LOGSTASH_HOST", "logstash")
    port = int(os.environ.get("LOGSTASH_PORT", "8080"))

    sender = LogstashSender(host, port, batch_size=50)
    sender.wait_for_ready()

    log.info("Starting live stream at rate=%s ev/s", rate)

    next_scenario = time.time() + random.randint(SCENARIO_MIN_INTERVAL, SCENARIO_MAX_INTERVAL)
    last_log = time.time()
    tick_count = 0

    while True:
        try:
            _emit_normal_tick(sender, rate)
            tick_count += 1

            if time.time() >= next_scenario:
                _emit_scenario(sender)
                next_scenario = time.time() + random.randint(
                    SCENARIO_MIN_INTERVAL, SCENARIO_MAX_INTERVAL
                )

            if time.time() - last_log > 60:
                log.info("Stream tick=%d, next scenario in %ds",
                         tick_count, int(next_scenario - time.time()))
                last_log = time.time()

            time.sleep(1.0)
        except Exception as e:
            log.error("Stream tick failed: %s", e, exc_info=True)
            time.sleep(5)


if __name__ == "__main__":
    run()
