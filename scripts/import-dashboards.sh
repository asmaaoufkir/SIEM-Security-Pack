#!/bin/sh
# Imports the SIEM Overview dashboard into Kibana via the saved-objects API.
# Idempotent: re-runs overwrite existing objects.

set -e

KIBANA_URL="${KIBANA_URL:-https://kibana:5601}"
USER="${ELASTIC_USER:-elastic}"
PASS="${ELASTIC_PASSWORD:?ELASTIC_PASSWORD must be set}"

echo "Waiting for Kibana at ${KIBANA_URL}..."
i=0
until curl -sk -u "${USER}:${PASS}" "${KIBANA_URL}/api/status" | grep -q '"level":"available"'; do
  i=$((i+1))
  if [ $i -gt 60 ]; then
    echo "Kibana not ready after 5 minutes. Aborting." >&2
    exit 1
  fi
  echo "  ...still waiting (${i}/60)"
  sleep 5
done
echo "Kibana is up."

for f in /dashboards/*.ndjson; do
  [ -f "$f" ] || continue
  echo "Importing $(basename "$f")..."
  RESP=$(curl -sk -X POST \
    -u "${USER}:${PASS}" \
    -H "kbn-xsrf: true" \
    --form file=@"$f" \
    "${KIBANA_URL}/api/saved_objects/_import?overwrite=true")
  echo "  Response: $RESP"
done

echo "Dashboard import complete."
echo ""
echo "Open: ${KIBANA_URL}/app/dashboards"
