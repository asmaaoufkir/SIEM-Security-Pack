#!/bin/bash
# Quick health check across the whole stack.

set -u

ELASTIC_PASS=$(grep '^ELASTIC_PASSWORD=' .env 2>/dev/null | cut -d= -f2- || echo "")

check() {
  local name="$1"
  local cmd="$2"
  printf "  %-25s " "$name"
  if eval "$cmd" >/dev/null 2>&1; then
    echo "OK"
  else
    echo "FAIL"
  fi
}

echo "SIEM Security Pack - health check"
echo "---------------------------------"
check "Docker daemon"          "docker info"
check "Elasticsearch container" "docker compose ps es01 | grep -q running"
check "Kibana container"        "docker compose ps kibana | grep -q running"
check "Logstash container"      "docker compose ps logstash | grep -q running"
check "Generator container"     "docker compose ps generator | grep -q running"
echo ""
echo "Endpoints:"
check "Elasticsearch HTTPS"     "curl -ksu elastic:${ELASTIC_PASS} https://localhost:9200 | grep -q cluster_name"
check "Kibana status API"       "curl -ks https://localhost:5601/api/status | grep -q available"
check "Logstash HTTP input"     "curl -s -o /dev/null -w '%{http_code}' http://localhost:8080 | grep -q '200\|405\|400'"
echo ""
echo "Indices:"
INDICES=$(curl -ksu "elastic:${ELASTIC_PASS}" "https://localhost:9200/_cat/indices/logs-*?v&h=index,docs.count,store.size" 2>/dev/null)
if [ -n "$INDICES" ]; then
  echo "$INDICES" | sed 's/^/  /'
else
  echo "  (no logs-* indices yet - the generator may still be seeding)"
fi
