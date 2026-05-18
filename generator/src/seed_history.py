"""
Generate 72 hours of historical events going back from "now".

The pattern - this is what makes screenshots compelling:
  * A baseline of normal activity following a daily business-hour curve
  * Several brute-force episodes concentrated between 02:00 and 04:00 UTC
    (the "3 AM spike" the user explicitly asked for)
  * One full web scanner sweep per day from a Russia/China IP
  * One Windows password spray
  * Scattered suspicious PowerShell process creations
  * Continuous firewall-blocked traffic from threat-origin IPs

After this seed runs, the dashboard already has a story to tell.
"""

from __future__ import annotations

import logging
import os
import random
from datetime import datetime, timedelta, timezone

from .scenarios import (
    baseline_normal_activity,
    firewall_threat_burst,
    hour_of_day_load,
    ssh_brute_force,
    suspicious_powershell,
    web_scanner_sweep,
    windows_failed_logon_spray,
)
from .sender import LogstashSender

log = logging.getLogger(__name__)


def generate_seed(hours: int = 72) -> list[dict]:
    """Build the full list of historical events, sorted by @timestamp."""
    now = datetime.now(timezone.utc).replace(microsecond=0)
    start = now - timedelta(hours=hours)
    events: list[dict] = []

    log.info("Generating %d hours of history from %s to %s", hours, start, now)

    # --- Baseline normal activity, hour-by-hour with business-hour shape ---
    for h in range(hours):
        block_start = start + timedelta(hours=h)
        load = hour_of_day_load(block_start.hour)
        events.extend(baseline_normal_activity(
            block_start,
            duration_min=60,
            auth_rate=int(30 * load),
            web_rate=int(200 * load),
            win_rate=int(40 * load),
            panw_rate=int(150 * load),
        ))

    # --- Brute-force episodes, mostly 02:00-04:00 UTC ---
    n_days = max(1, hours // 24)
    for day in range(n_days):
        day_start = start + timedelta(days=day)
        # 1-2 episodes during quiet hours
        for _ in range(random.randint(1, 2)):
            spike_hour = random.choice([2, 3, 4])
            spike_minute = random.randint(0, 50)
            spike_ts = day_start.replace(
                hour=spike_hour, minute=spike_minute, second=0
            )
            if spike_ts > now:
                continue
            events.extend(ssh_brute_force(
                spike_ts,
                duration_min=random.randint(20, 45),
                intensity=random.randint(80, 200),
            ))
        # 1 episode during the day
        day_ts = day_start.replace(
            hour=random.randint(10, 17), minute=random.randint(0, 59)
        )
        if day_ts <= now:
            events.extend(ssh_brute_force(
                day_ts, duration_min=15, intensity=40,
            ))

    # --- Web scanner sweeps - 1 per day ---
    for day in range(n_days):
        day_start = start + timedelta(days=day)
        ts = day_start.replace(
            hour=random.randint(0, 23), minute=random.randint(0, 59)
        )
        if ts <= now:
            events.extend(web_scanner_sweep(ts, duration_min=random.randint(5, 20)))

    # --- Windows password spray ---
    for day in range(n_days):
        if random.random() < 0.7:
            day_start = start + timedelta(days=day)
            ts = day_start.replace(
                hour=random.choice([3, 4, 11, 14, 22]),
                minute=random.randint(0, 59),
            )
            if ts <= now:
                events.extend(windows_failed_logon_spray(ts))

    # --- Scattered suspicious PowerShell ---
    for _ in range(random.randint(15, 30)):
        ts = start + timedelta(
            seconds=random.randint(0, hours * 3600)
        )
        events.extend(suspicious_powershell(ts))

    # --- Continuous firewall threat hits ---
    for h in range(0, hours, 2):
        ts = start + timedelta(hours=h, minutes=random.randint(0, 60))
        if ts <= now:
            events.extend(firewall_threat_burst(ts, duration_min=10))

    events.sort(key=lambda e: e["@timestamp"])
    log.info("Generated %d events for seed", len(events))
    return events


def run() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s [seed] %(message)s",
    )
    hours = int(os.environ.get("SEED_HOURS", "72"))
    host = os.environ.get("LOGSTASH_HOST", "logstash")
    port = int(os.environ.get("LOGSTASH_PORT", "8080"))

    sender = LogstashSender(host, port, batch_size=200)
    sender.wait_for_ready()

    events = generate_seed(hours=hours)
    log.info("Sending %d events to %s:%s", len(events), host, port)

    sent = 0
    for i, ev in enumerate(events, 1):
        sender.send_one(ev)
        sent += 1
        if i % 500 == 0:
            log.info("Seed progress: %d/%d", i, len(events))

    log.info("Seed complete: %d events sent", sent)


if __name__ == "__main__":
    run()
