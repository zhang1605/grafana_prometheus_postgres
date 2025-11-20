# PostgreSQL Database Monitoring Stack

A complete Docker Compose stack for monitoring PostgreSQL databases using Prometheus and Grafana, with automated sample data generation for testing and demonstration purposes.

## Features

- **PostgreSQL 15** - Production-ready database with health checks
- **Prometheus** - Time-series metrics collection and storage
- **Postgres Exporter** - Exposes PostgreSQL metrics to Prometheus
- **Grafana** - Beautiful dashboards and visualizations
- **Python Data Inserter** - Automated sample data generation
- **Pre-configured Dashboard** - Ready-to-use PostgreSQL monitoring dashboard
- **Auto-provisioning** - Grafana datasources configured automatically

## Architecture

```
┌─────────────────┐
│   PostgreSQL    │
│   (port 5432)   │
└────────┬────────┘
         │
         ├─────────────────┐
         │                 │
         ▼                 ▼
┌─────────────────┐  ┌──────────────────┐
│ Postgres        │  │  Python Data     │
│ Exporter        │  │  Inserter        │
│ (port 9187)     │  │                  │
└────────┬────────┘  └──────────────────┘
         │
         ▼
┌─────────────────┐
│   Prometheus    │
│   (port 9090)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│    Grafana      │
│   (port 3000)   │
└─────────────────┘
```

## Prerequisites

- Docker (version 20.10 or higher)
- Docker Compose (version 2.0 or higher)

## Quick Start

### 1. Clone or navigate to the repository

```bash
cd db_monitor_stack
```

### 2. Start the stack

```bash
docker-compose up -d
```

This will start all services in the background. The first run will take a few minutes to download images and build the Python service.

### 3. Verify services are running

```bash
docker-compose ps
```

All services should show as "Up" or "healthy".

### 4. Access Grafana

Open your browser and go to: **http://localhost:3000**

- **Username**: `admin`
- **Password**: `admin`

(You may be prompted to change the password on first login)

### 5. View the dashboard

1. Go to **Dashboards** (hamburger menu → Dashboards)
2. Click on **"PostgreSQL Monitoring Dashboard"**
3. Watch real-time metrics as the Python inserter adds data!

## Services and Access Points

| Service | URL | Credentials | Description |
|---------|-----|-------------|-------------|
| Grafana | http://localhost:3000 | admin/admin | Visualization and dashboards |
| Prometheus | http://localhost:9090 | - | Metrics storage and queries |
| PostgreSQL | localhost:5432 | monitoring_user/monitoring_password | Database |
| Postgres Exporter | http://localhost:9187/metrics | - | PostgreSQL metrics endpoint |

## Dashboard Metrics

The pre-configured Grafana dashboard includes:

- **Database Status** - PostgreSQL uptime indicator
- **Transaction Rate** - Commits and rollbacks per second
- **Active Connections** - Current vs maximum connections
- **Row Operations** - Inserts, updates, deletes per second
- **Database Size** - Current size and growth over time
- **Cache Hit Ratio** - Memory cache efficiency (should be >95%)
- **Conflicts & Deadlocks** - Database health indicators
- **I/O Performance** - Disk reads vs cache hits

## Database Schema

The database is automatically initialized with two tables:

### `metrics` table
Stores system metrics with automatic cleanup (keeps last 10,000 records)
```sql
- id (serial)
- metric_name (varchar)
- metric_value (float)
- recorded_at (timestamp)
```

### `transactions` table
Stores sample transaction data with automatic cleanup (keeps last 10,000 records)
```sql
- id (serial)
- user_id (integer)
- amount (decimal)
- transaction_type (varchar)
- status (varchar)
- created_at (timestamp)
```

## Python Data Inserter

The Python service continuously inserts sample data every 10 seconds:
- 5 metrics per cycle (cpu_usage, memory_usage, disk_usage, network_latency, active_connections)
- 1-5 random transactions per cycle
- Auto-cleanup every 100 iterations to prevent unlimited database growth

### View insertion logs

```bash
docker-compose logs -f python_data_inserter
```

## Common Operations

### Stop the stack

```bash
docker-compose down
```

### Stop and remove all data (including volumes)

```bash
docker-compose down -v
```

### Restart a specific service

```bash
docker-compose restart grafana
```

### View logs for a service

```bash
docker-compose logs -f postgres
docker-compose logs -f prometheus
```

### Rebuild after code changes

```bash
docker-compose up -d --build python_data_inserter
```

## Customization

### Modify data insertion

Edit `python_inserter/data_inserter.py` to change:
- Metrics being inserted
- Insertion frequency (default: 10 seconds)
- Data ranges and types
- Cleanup thresholds (default: 10,000 records)

After changes:
```bash
docker-compose up -d --build python_data_inserter
```

### Change Prometheus scrape interval

Edit `prometheus.yml` and modify `scrape_interval` (default: 15s), then restart:
```bash
docker-compose restart prometheus
```

### Add custom Grafana dashboards

1. Place dashboard JSON files in `grafana/provisioning/dashboards/`
2. Restart Grafana:
```bash
docker-compose restart grafana
```

### Change database credentials

Update credentials in `docker-compose.yml` for these services:
- `postgres` environment variables
- `postgres_exporter` DATA_SOURCE_NAME
- `python_data_inserter` environment variables

Then recreate the stack:
```bash
docker-compose down -v
docker-compose up -d
```

## Troubleshooting

### Dashboard panels show "No data"

1. Check that Prometheus is scraping metrics:
   - Go to http://localhost:9090/targets
   - Verify "postgres" target is UP

2. Verify datasource configuration:
   - In Grafana, go to Configuration → Data Sources
   - Check that Prometheus datasource exists and is set as default

3. Restart Grafana:
   ```bash
   docker-compose restart grafana
   ```

### PostgreSQL connection errors

Check PostgreSQL logs:
```bash
docker-compose logs postgres
```

Verify the database is healthy:
```bash
docker-compose ps postgres
```

### Python inserter not working

View logs to see errors:
```bash
docker-compose logs python_data_inserter
```

Common issues:
- Database not ready yet (wait 10-15 seconds after startup)
- Connection credentials mismatch

## Project Structure

```
db_monitor_stack/
├── docker-compose.yml              # Main orchestration file
├── prometheus.yml                  # Prometheus configuration
├── init-scripts/
│   └── 01-init.sql                 # Database initialization
├── grafana/
│   └── provisioning/
│       ├── datasources/
│       │   └── prometheus.yml      # Grafana datasource config
│       └── dashboards/
│           ├── dashboard.yml       # Dashboard provisioning config
│           └── postgres_monitoring.json  # Pre-built dashboard
├── python_inserter/
│   ├── Dockerfile                  # Python service container
│   ├── requirements.txt            # Python dependencies
│   └── data_inserter.py            # Data insertion script
└── README.md                       # This file
```

## Technologies Used

- **PostgreSQL 15 Alpine** - Lightweight database
- **Prometheus** - Metrics collection and storage
- **Postgres Exporter** - PostgreSQL metrics exporter
- **Grafana** - Metrics visualization
- **Python 3.11** - Data generation script
- **psycopg2** - PostgreSQL adapter for Python
- **Docker & Docker Compose** - Containerization

## Use Cases

This stack is perfect for:

- Learning database monitoring and observability
- Testing database performance under load
- Demonstrating Grafana dashboards
- Developing custom PostgreSQL metrics and visualizations
- Training and educational purposes
- Local development monitoring setup

## License

This project is open source and available for educational and demonstration purposes.

## Contributing

Feel free to submit issues, fork the repository, and create pull requests for any improvements.
