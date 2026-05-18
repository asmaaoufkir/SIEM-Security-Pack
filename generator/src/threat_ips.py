"""
Real public IP ranges by country, used to make GeoIP maps look authentic.

Sources: RIR delegation files (APNIC, RIPE, AfriNIC, ARIN, LACNIC).
These are sampled CIDR blocks - not specific hosts - so generated logs
look like distributed botnet traffic from real countries on the GeoIP map.
"""

from __future__ import annotations

import ipaddress
import random
from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class CountryBlock:
    country: str
    iso: str
    cidrs: tuple[str, ...]


# Threat-origin countries commonly seen in SOC dashboards.
# CIDR blocks are real registry allocations, but we pick random hosts inside.
THREAT_BLOCKS: List[CountryBlock] = [
    CountryBlock("Russia", "RU", (
        "5.8.0.0/16", "31.184.192.0/19", "37.9.0.0/16", "46.61.0.0/16",
        "77.88.0.0/18", "91.214.0.0/16", "176.103.128.0/19", "188.119.64.0/18",
    )),
    CountryBlock("China", "CN", (
        "1.0.1.0/24", "14.0.0.0/14", "27.0.0.0/12", "36.0.0.0/14",
        "42.0.0.0/14", "58.16.0.0/12", "117.0.0.0/12", "180.96.0.0/12",
        "218.0.0.0/13", "222.128.0.0/12",
    )),
    CountryBlock("North Korea", "KP", (
        "175.45.176.0/22", "210.52.109.0/24",
    )),
    CountryBlock("Iran", "IR", (
        "2.144.0.0/14", "5.22.0.0/17", "31.7.64.0/19", "37.156.128.0/17",
        "78.39.0.0/16", "91.99.0.0/16",
    )),
    CountryBlock("Brazil", "BR", (
        "177.0.0.0/12", "189.0.0.0/12", "200.0.0.0/12", "201.0.0.0/12",
    )),
    CountryBlock("Vietnam", "VN", (
        "14.160.0.0/11", "27.64.0.0/12", "42.112.0.0/12", "115.72.0.0/13",
    )),
    CountryBlock("India", "IN", (
        "27.0.0.0/8", "59.144.0.0/12", "115.240.0.0/12", "117.192.0.0/10",
    )),
    CountryBlock("Ukraine", "UA", (
        "5.58.0.0/16", "31.43.0.0/16", "37.55.0.0/16", "46.118.0.0/15",
    )),
    CountryBlock("Romania", "RO", (
        "5.2.128.0/17", "37.120.0.0/14", "79.112.0.0/12",
    )),
    CountryBlock("Turkey", "TR", (
        "5.46.0.0/15", "31.142.0.0/15", "78.135.0.0/16", "176.232.0.0/14",
    )),
    CountryBlock("Nigeria", "NG", (
        "41.58.0.0/16", "41.86.0.0/15", "102.65.0.0/16",
    )),
]

# Legitimate user origin countries (lower attack ratio)
LEGITIMATE_BLOCKS: List[CountryBlock] = [
    CountryBlock("France", "FR", (
        "2.0.0.0/12", "80.12.0.0/16", "82.224.0.0/12", "90.0.0.0/9",
    )),
    CountryBlock("United States", "US", (
        "3.0.0.0/9", "8.0.0.0/9", "24.0.0.0/12", "50.16.0.0/14",
        "52.0.0.0/11", "54.144.0.0/12",
    )),
    CountryBlock("United Kingdom", "GB", (
        "5.64.0.0/12", "31.94.0.0/16", "81.128.0.0/12", "86.128.0.0/10",
    )),
    CountryBlock("Germany", "DE", (
        "5.10.0.0/15", "31.16.0.0/13", "46.4.0.0/16", "78.46.0.0/15",
        "85.214.0.0/15",
    )),
    CountryBlock("Canada", "CA", (
        "24.222.0.0/16", "70.50.0.0/15", "99.224.0.0/11",
    )),
    CountryBlock("Japan", "JP", (
        "1.32.0.0/12", "27.80.0.0/12", "60.32.0.0/12", "126.0.0.0/8",
    )),
]


def random_ip_in_cidr(cidr: str) -> str:
    """Pick a random usable host in a CIDR block."""
    net = ipaddress.ip_network(cidr, strict=False)
    # Avoid network/broadcast for /24 and smaller
    hosts = list(net.hosts()) if net.num_addresses <= 256 else None
    if hosts:
        return str(random.choice(hosts))
    # For large blocks, generate random offset
    offset = random.randint(1, net.num_addresses - 2)
    return str(ipaddress.ip_address(int(net.network_address) + offset))


def random_threat_ip() -> tuple[str, str, str]:
    """Return (ip, country_name, iso_code) from threat-origin pool."""
    block = random.choice(THREAT_BLOCKS)
    cidr = random.choice(block.cidrs)
    return random_ip_in_cidr(cidr), block.country, block.iso


def random_legit_ip() -> tuple[str, str, str]:
    """Return (ip, country_name, iso_code) from legitimate-user pool."""
    block = random.choice(LEGITIMATE_BLOCKS)
    cidr = random.choice(block.cidrs)
    return random_ip_in_cidr(cidr), block.country, block.iso


# A pool of "persistent attacker" IPs that show up repeatedly - this creates
# the "top 10 source IPs" leaderboard signature on the dashboard.
def make_persistent_attackers(n: int = 15) -> list[tuple[str, str, str]]:
    attackers = []
    for _ in range(n):
        attackers.append(random_threat_ip())
    return attackers
