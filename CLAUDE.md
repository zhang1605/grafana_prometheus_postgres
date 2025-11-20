# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

This is a Docker Compose stack for monitoring PostgreSQL databases using Prometheus and Grafana. It includes a Python data inserter that continuously generates sample data for demonstration purposes.

## Architecture

The stack consists of 5 services that communicate over a shared Docker network (`monitoring_network`):

1. **postgres** - PostgreSQL 15 database with health checks
2. **postgres_exporter** - Exposes PostgreSQL metrics in Prometheus format (port 9187)
3. **prometheus** - Scrapes and stores metrics (port 9090)
4. **grafana** - Visualizes metrics (port 3000)
5. **python_data_inserter** - Continuously inserts sample data every 10 seconds

### Data Flow
```
PostgreSQL → postgres_exporter → Prometheus → Grafana
              ↑
              |
    python_data_inserter
```

### Key Configuration Points

- **Datasource UID**: The Grafana datasource must have `uid: prometheus` to match dashboard queries
- **Database credentials**: All services use `monitoring_user` / `monitoring_password` / `monitoring_db`
- **Healthcheck**: PostgreSQL healthcheck must specify the database: `pg_isready -U monitoring_user -d monitoring_db`

## Common Commands

### Start the stack
```bash
docker-compose up -d
```

### Stop the stack
```bash
docker-compose down
```

### Stop and remove all data (including volumes)
```bash
docker-compose down -v
```

### View logs
```bash
docker-compose logs -f [service_name]
# Examples:
docker-compose logs -f python_data_inserter
docker-compose logs -f postgres
```

### Restart a specific service
```bash
docker-compose restart [service_name]
# Examples:
docker-compose restart grafana
docker-compose restart postgres
```

### Rebuild Python inserter after code changes
```bash
docker-compose up -d --build python_data_inserter
```

## Access Points

- **Grafana**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **PostgreSQL**: localhost:5432 (monitoring_user/monitoring_password)
- **Postgres Exporter metrics**: http://localhost:9187/metrics

## Database Schema

The database is initialized with two tables via `init-scripts/01-init.sql`:

1. **metrics** - System metrics (cpu_usage, memory_usage, etc.)
   - Auto-cleanup keeps last 10,000 records
2. **transactions** - Sample transaction data
   - Auto-cleanup keeps last 10,000 records

## Python Data Inserter

The Python service (`python_inserter/data_inserter.py`) runs continuously and:
- Inserts 5 metrics every 10 seconds
- Inserts 1-5 random transactions every 10 seconds
- Cleans up old data every 100 iterations to prevent unlimited growth

Configuration is via environment variables (set in docker-compose.yml):
- DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

## Grafana Dashboard

The pre-built dashboard is at `grafana/provisioning/dashboards/postgres_monitoring.json`. It includes:
- Database status and health metrics
- Transaction rates (commits/rollbacks)
- Connection usage
- Row operations (inserts/updates/deletes)
- Cache hit ratio
- Database size over time

**Important**: If dashboard panels don't auto-load, verify the datasource UID is set to `prometheus` in `grafana/provisioning/datasources/prometheus.yml`.

## Modifying the Stack

### Adding new metrics to Python inserter
Edit `python_inserter/data_inserter.py`, modify the `metrics` list in `insert_metrics()`, then rebuild:
```bash
docker-compose up -d --build python_data_inserter
```

### Changing Prometheus scrape interval
Edit `prometheus.yml`, change `scrape_interval`, then restart:
```bash
docker-compose restart prometheus
```

### Importing custom Grafana dashboards
Place dashboard JSON files in `grafana/provisioning/dashboards/` and restart Grafana.
