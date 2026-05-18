# ECS Field Mapping

Every panel in the SIEM Overview dashboard queries ECS-standard field names. This document lists each field, which source(s) populate it, and which dashboard panel consumes it.

## Core fields

| ECS field | Populated by | Used by panel(s) |
|---|---|---|
| `@timestamp` | All 4 sources | Timeline, all time-based aggregations |
| `event.kind` | All 4 sources (set to `event`) | (filter) |
| `event.category` | All 4 sources | MITRE Coverage |
| `event.module` | All 4 sources | Events by Source, Timeline split |
| `event.dataset` | All 4 sources | Data stream routing |
| `event.outcome` | auth_ssh, nginx, windows, panw | Failed Auth KPI, Failed Auth Timeline |
| `event.action` | auth_ssh, windows, panw | (drilldown) |

## Authentication (auth_ssh, windows)

| ECS field | auth.log source | Windows source | Dashboard use |
|---|---|---|---|
| `user.name` | grok: `USERNAME` after "Failed/Accepted for" | winlog.event_data.TargetUserName | (drilldown) |
| `source.ip` | grok: `IP` after "from" | winlog.event_data.IpAddress | World Map, Top Attackers, Top Countries |
| `source.port` | grok | event_data | — |
| `source.geo.country_name` | geoip plugin | geoip plugin | Top Countries |
| `source.geo.country_iso_code` | geoip plugin | geoip plugin | World Map (region_map join key) |
| `source.geo.location` | geoip plugin (geo_point) | geoip plugin | Coordinate Map (if used) |
| `source.as.organization.name` | geoip ASN plugin | geoip ASN plugin | (drilldown enrichment) |
| `host.hostname` | grok: `HOSTNAME` | winlog.computer_name | (drilldown) |
| `process.name` | "sshd" (constant) | winlog.event_data.NewProcessName | Suspicious PowerShell rule |

## Web (nginx)

| ECS field | Source | Dashboard use |
|---|---|---|
| `url.original` | grok from access.log | (drilldown) |
| `url.path` | sub-grok of url.original | Web Attacks pivot |
| `url.query` | sub-grok of url.original | SQLi / XSS / Traversal detection |
| `http.request.method` | grok | — |
| `http.response.status_code` | grok | event.outcome derivation |
| `http.response.body.bytes` | grok | — |
| `user_agent.original` | grok | Scanner detection |
| `user_agent.name` | useragent plugin | (drilldown) |

## Network (Palo Alto)

| ECS field | PAN-OS column | Notes |
|---|---|---|
| `source.ip` | `src` | rename in 40-paloalto.conf |
| `source.port` | `src_port` | converted to integer |
| `source.user.name` | `srcuser` | — |
| `destination.ip` | `dst` | — |
| `destination.port` | `dst_port` | — |
| `network.application` | `application` | — |
| `network.transport` | `protocol` | — |
| `network.bytes` | derived | source.bytes + destination.bytes |
| `rule.name` | `rule_name` | — |
| `observer.vendor` | constant "Palo Alto Networks" | — |
| `observer.product` | constant "PAN-OS" | — |
| `observer.type` | constant "firewall" | — |

## Threat intelligence (set by pipelines)

| ECS field | When set |
|---|---|
| `threat.tactic.name` | failed auth → "Credential Access"; web SQLi → "Initial Access"; etc. |
| `threat.tactic.id` | matching MITRE ATT&CK tactic ID (TA00xx) |
| `threat.technique.name` | "Brute Force", "Exploit Public-Facing Application", "PowerShell"... |
| `threat.technique.id` | T1110, T1190, T1059.001, T1078, T1136 |

These power the **MITRE ATT&CK Techniques Observed** table.

## Data streams

All events land in data streams named `logs-<dataset>-default`:

- `logs-system.auth-default`
- `logs-nginx.access-default`
- `logs-windows.security-default`
- `logs-panw.panos-default`

The Kibana data view `logs-*` (auto-created by the importer) matches all four.

## Why ECS matters

A client's Cisco ASA emits `sourceAddress`; a Fortinet FortiGate emits `srcip`; a Palo Alto emits `src`. The dashboard panels all query `source.ip`. **Adding a new vendor means writing one pipeline file, not rebuilding the dashboard.** That's the single most important quality of this pack.
