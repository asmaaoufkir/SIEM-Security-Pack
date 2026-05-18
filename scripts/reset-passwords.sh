#!/bin/bash
# Regenerate kibana_system password (use after rotating ELASTIC_PASSWORD).

set -e

source .env

docker compose exec es01 \
  curl -s -X POST --cacert config/certs/ca/ca.crt \
    -u "elastic:${ELASTIC_PASSWORD}" \
    -H "Content-Type: application/json" \
    "https://localhost:9200/_security/user/kibana_system/_password" \
    -d "{\"password\":\"${KIBANA_PASSWORD}\"}"

echo ""
echo "kibana_system password reset. Restart Kibana: docker compose restart kibana"
