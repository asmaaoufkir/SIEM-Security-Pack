# Installation Guide

## Prerequisites

- Docker Engine 24+ with Compose v2 (`docker compose version` must succeed)
- 4 GiB free RAM (Elasticsearch alone reserves 2 GiB)
- 5 GiB free disk for the volumes
- Ports `9200`, `5601`, `5044`, `5514/udp`, `8080` available on the host

### Linux: vm.max_map_count

Elasticsearch requires:

```bash
sudo sysctl -w vm.max_map_count=262144
# Persist:
echo "vm.max_map_count=262144" | sudo tee -a /etc/sysctl.conf
```

### Windows: WSL2

Run `docker compose` from inside a WSL2 distribution, not from PowerShell directly — the bind-mount permissions on the Logstash pipeline files are unreliable from native Windows paths.

## Step-by-step install

### 1. Configure

```bash
cp .env.example .env
```

Edit `.env` and **change at minimum**:

- `ELASTIC_PASSWORD` — the master password for the `elastic` user
- `KIBANA_PASSWORD` — used internally for the `kibana_system` service account
- `ENCRYPTION_KEY` — a 32+ character string for Kibana saved-object encryption

### 2. Start

```bash
make up
```

What happens:

1. `setup` container generates a self-signed CA and per-service certs in the shared `certs` volume
2. `es01` boots with `xpack.security` enabled, TLS on HTTP and transport
3. `setup` waits for ES, then sets the `kibana_system` user password
4. `kibana` boots, talks to `es01` over HTTPS with cert verification
5. `logstash` starts 6 pipelines (input + 4 sources + output) and connects to ES
6. `dashboard-importer` (one-shot) uploads `siem-overview.ndjson` to Kibana
7. `generator` starts, seeds 72 h of history (~5-10 min), then streams live

Total time to "dashboard with data": **~3 minutes**.

### 3. Verify

```bash
make health
```

You should see all components `OK` and at least 4 indices under `logs-*`:

- `logs-system.auth-default`
- `logs-nginx.access-default`
- `logs-windows.security-default`
- `logs-panw.panos-default`

### 4. Open Kibana

Browse to `https://localhost:5601`. Accept the self-signed certificate (it's expected — see below for replacing it).

Username: `elastic` — Password: from `.env`.

The "SIEM Overview - Security Pack" dashboard is on the home page (`/app/dashboards`).

## Troubleshooting

### "Kibana not ready" loop

Run `docker compose logs kibana | tail -50`. Common causes:

- Wrong `KIBANA_PASSWORD` between containers: run `./scripts/reset-passwords.sh`
- ES still starting: `docker compose logs es01 | grep -i error`

### Generator container keeps restarting

```bash
docker compose logs generator | tail -50
```

The most likely cause is Logstash not yet ready on port 8080. The generator retries internally — wait 60 s. If it persists, check `docker compose logs logstash | grep -i error`.

### No data in the dashboard

1. Confirm indices exist: `make health` should list `logs-*` indices with `docs.count > 0`
2. Refresh the dashboard's time range to "Last 24 hours" (the seed is at `now-72h..now`)
3. If indices exist but the dashboard is empty, the data view `siem-logs-data-view` may not be linked. In Kibana → Stack Management → Data Views, ensure `logs-*` exists and matches your indices.

### Replacing the self-signed cert

For a public-facing deployment, mount real certificates into the `certs` volume before first run, or replace them after install. See `docs/PRODUCTION.md` (not included in this pack — generate per-deployment).

### Wiping everything

```bash
make clean   # docker compose down -v
```

This destroys the ES data, the certs volume, and the generator state — your next `make up` will reseed 72 h of history fresh.
