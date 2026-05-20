# SIEM Security Pack — convenience targets
# Usage: make <target>

COMPOSE := docker compose

.PHONY: help up down restart logs ps clean reset bootstrap import-dashboards \
        seed stream health backup

help:
	@echo "SIEM Security Pack"
	@echo "------------------"
	@echo "  make up                 - Start the full stack (TLS, ES, Kibana, Logstash, generator)"
	@echo "  make down               - Stop containers (keep volumes)"
	@echo "  make restart            - Restart all services"
	@echo "  make logs               - Tail all logs"
	@echo "  make ps                 - List service status"
	@echo "  make health             - Check all components are healthy"
	@echo "  make import-dashboards  - Re-run dashboard import"
	@echo "  make seed               - Re-run historical 72h seed only"
	@echo "  make stream             - Restart live generator stream"
	@echo "  make clean              - Stop and remove volumes (DESTRUCTIVE)"
	@echo "  make reset              - clean + up (full reinstall)"

up:
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env from .env.example"; fi
	$(COMPOSE) up -d
	@echo ""
	@echo "Stack starting. Access Kibana at https://localhost:5601"
	@echo "User: elastic    Password: see ELASTIC_PASSWORD in .env"

down:
	$(COMPOSE) down

restart:
	$(COMPOSE) restart

logs:
	$(COMPOSE) logs -f --tail=100

ps:
	$(COMPOSE) ps --format "{{.Names}}\t{{.Status}}"

health:
	@bash scripts/health-check.sh

import-dashboards:
	$(COMPOSE) up dashboard-importer

seed:
	$(COMPOSE) exec generator python -m src.seed_history

stream:
	$(COMPOSE) restart generator

clean:
	$(COMPOSE) down -v

reset: clean up
