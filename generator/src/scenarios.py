"""
Attack scenarios - compose multiple events to create recognizable patterns
on the dashboard. Each scenario is a sequence of events with realistic timing.

The "3 AM brute force spike" and "web scanner sweep" are designed to be
visually obvious on the time-series chart.
"""

from __future__ import annotations

import random
from datetime import datetime, timedelta
from typing import Iterator

from .events import (
    auth_event,
    nginx_event,
    paloalto_event,
    windows_event,
)
from .threat_ips import random_threat_ip


def ssh_brute_force(start: datetime, *, duration_min: int = 30,
                    intensity: int = 80) -> Iterator[dict]:
    """A single IP hammering SSH with bad passwords.

    Emits `intensity` failed logins over `duration_min`, then maybe 1 success.
    """
    attacker = random_threat_ip()
    target_user = random.choice(["root", "admin", "ubuntu", "oracle"])
    span = timedelta(minutes=duration_min)
    for i in range(intensity):
        offset = span * (i / intensity)
        # add small jitter
        jitter = timedelta(seconds=random.randint(-5, 5))
        ts = start + offset + jitter
        yield auth_event(ts, success=False, attacker=True,
                         source=attacker, username=target_user)
    # 5% chance the attack succeeds at the end
    if random.random() < 0.05:
        yield auth_event(start + span, success=True, attacker=True,
                         source=attacker, username=target_user)


def web_scanner_sweep(start: datetime, *, duration_min: int = 10) -> Iterator[dict]:
    """A scanner walks the application looking for vulnerable endpoints."""
    attacker = random_threat_ip()
    n = random.randint(40, 90)
    span = timedelta(minutes=duration_min)
    for i in range(n):
        ts = start + span * (i / n)
        attack = random.choice(["scan", "scan", "scan", "sqli", "xss", "traversal"])
        yield nginx_event(ts, attack_type=attack, source=attacker)


def windows_failed_logon_spray(start: datetime, *, duration_min: int = 20) -> Iterator[dict]:
    """Password spray: one attacker, many usernames, few attempts per user."""
    attacker = random_threat_ip()
    span = timedelta(minutes=duration_min)
    targets = [
        "administrator", "admin", "asmaa.benali", "marc.dubois",
        "sophie.martin", "alex.chen", "svc_backup", "svc_sql",
    ]
    n = 60
    for i in range(n):
        ts = start + span * (i / n)
        yield windows_event(
            ts, event_id="4625",
            source=attacker,
            username=random.choice(targets),
        )


def suspicious_powershell(start: datetime) -> Iterator[dict]:
    """A single, eye-catching process-creation event."""
    yield windows_event(start, event_id="4688")


def firewall_threat_burst(start: datetime, *, duration_min: int = 15) -> Iterator[dict]:
    """Firewall drops a burst of suspicious traffic."""
    attacker = random_threat_ip()
    span = timedelta(minutes=duration_min)
    n = random.randint(20, 50)
    for i in range(n):
        ts = start + span * (i / n)
        yield paloalto_event(ts, threat=True, source=attacker)


def baseline_normal_activity(start: datetime, *, duration_min: int = 60,
                             auth_rate: int = 30, web_rate: int = 200,
                             win_rate: int = 40, panw_rate: int = 150) -> Iterator[dict]:
    """Background of legitimate traffic. Mix matters for ratio realism."""
    span = timedelta(minutes=duration_min)

    for i in range(auth_rate):
        ts = start + span * (i / auth_rate)
        # 80% success, 20% legitimate typos
        yield auth_event(ts, success=random.random() > 0.2, attacker=False)

    for i in range(web_rate):
        ts = start + span * (i / web_rate)
        yield nginx_event(ts)

    for i in range(win_rate):
        ts = start + span * (i / win_rate)
        eid = random.choices(
            ["4624", "4634", "4688", "4672"],
            weights=[40, 30, 25, 5],
        )[0]
        yield windows_event(ts, event_id=eid)

    for i in range(panw_rate):
        ts = start + span * (i / panw_rate)
        yield paloalto_event(ts, threat=False)


def hour_of_day_load(hour: int) -> float:
    """Return a multiplier for normal activity at a given UTC hour.

    Business hours peak (~9-18), night low. Attackers don't follow this curve.
    """
    if 9 <= hour <= 18:
        return 1.0
    if 6 <= hour <= 22:
        return 0.5
    return 0.2  # 23-05 -> quiet hours, where attacks stand out
