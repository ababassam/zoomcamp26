# Docker Workshop - NYC Taxi Data Pipeline

A containerized data pipeline for ingesting and processing NYC yellow and green taxi trip data into PostgreSQL using Docker and Python.

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Usage](#usage)
  - [Starting the Services](#starting-the-services)
  - [Data Ingestion](#data-ingestion)
  - [Accessing PostgreSQL](#accessing-postgresql)
  - [Accessing pgAdmin](#accessing-pgadmin)
- [Data Sources](#data-sources)
- [Configuration](#configuration)
- [Supported Taxi Data](#supported-taxi-data)
- [Database Schema](#database-schema)
- [Troubleshooting](#troubleshooting)
- [Development](#development)

## Overview

This project provides a dockerized solution for ingesting NYC taxi trip data into a PostgreSQL database. It supports both yellow and green taxi data from NYC TLC (Taxi and Limousine Commission) and includes taxi zone lookup tables.

The pipeline is built with:
- **Docker & Docker Compose** for containerization and orchestration
- **PostgreSQL 18** for data storage
- **Python 3.13** with Pandas and SQLAlchemy for data processing
- **pgAdmin** for database management interface
- **UV** for Python dependency management

## Features

✅ Support for both yellow and green taxi data
✅ Efficient chunked data ingestion for large datasets
✅ Automatic database schema creation
✅ Taxi zone lookup table ingestion
✅ Docker containerization for easy deployment
✅ pgAdmin web interface for database management
✅ Configurable ingestion parameters
✅ Progress tracking with progress bars

## Prerequisites

- Docker and Docker Compose installed
- Git (for cloning the repository)
- Optional: Python 3.13+ (for local development)

### Installation

**macOS/Linux/Windows with WSL:**
```bash
# Install Docker Desktop from https://www.docker.com/products/docker-desktop
# It includes both Docker and Docker Compose
```

Verify installation:
```bash
docker --version
docker compose --version
```

## Project Structure

```
docker-workshop/
├── README.md                          # This file
├── pipeline/
│   ├── Dockerfile                     # Container image definition
│   ├── docker-compose.yml             # Multi-container orchestration
│   ├── ingest_data.py                 # Data ingestion script
│   ├── pyproject.toml                 # Python dependencies
│   ├── uv.lock                        # Locked dependency versions
│   ├── README.md                      # Pipeline-specific documentation
│   ├── main.py                        # Additional pipeline logic
│   ├── pipeline.py                    # Pipeline configuration
│   ├── homework.ipynb                 # Jupyter notebook for analysis
│   └── Notebook.ipynb                 # Additional analysis notebook
```

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/Muslimbiliouner/docker-workshop.git
cd docker-workshop
```

### 2. Navigate to Pipeline Directory

```bash
cd pipeline
```

### 3. Build Docker Images

```bash
docker compose build
```

This builds the custom ingestion service image from the Dockerfile.

### 4. Start Services

```bash
docker compose up -d
```

This starts:
- **PostgreSQL** database on `localhost:5432`
- **pgAdmin** web interface on `localhost:8085`

Verify services are running:
```bash
docker compose ps
```

## Usage

### Starting the Services

**Start all services:**
```bash
docker compose up -d
```

**View logs:**
```bash
# All services
docker compose logs -f

# Specific service
docker compose logs -f pgdatabase
docker compose logs -f pgadmin
```

**Stop all services:**
```bash
docker compose down
```

**Stop and remove all data:**
```bash
docker compose down -v
```

### Data Ingestion

#### Ingest Green Taxi Data with Zone Lookup (Recommended)

Ingest green taxi data for November 2025 along with taxi zone lookup:

```bash
docker compose run --rm ingest_data_service \
  --data-type green \
  --year 2025 \
  --month 11 \
  --pg-host pgdatabase \
  --ingest-zones
```

#### Ingest Green Taxi Data Only

```bash
docker compose run --rm ingest_data_service \
  --data-type green \
  --year 2025 \
  --month 11 \
  --pg-host pgdatabase
```

#### Ingest Yellow Taxi Data

```bash
docker compose run --rm ingest_data_service \
  --data-type yellow \
  --year 2024 \
  --month 12 \
  --pg-host pgdatabase \
  --ingest-zones
```

#### Ingest Multiple Months

Bash script to ingest multiple months:

```bash
#!/bin/bash

for month in {1..12}; do
  docker compose run --rm ingest_data_service \
    --data-type green \
    --year 2024 \
    --month $month \
    --pg-host pgdatabase
done
```

#### Advanced Options

```bash
docker compose run --rm ingest_data_service \
  --data-type green \
  --year 2025 \
  --month 11 \
  --pg-host pgdatabase \
  --pg-user root \
  --pg-pass root \
  --pg-port 5432 \
  --pg-db ny_taxi \
  --target-table green_taxi_2025_11 \
  --chunksize 50000 \
  --ingest-zones
```

### Accessing PostgreSQL

#### Using Docker

```bash
docker exec -it pgdatabase psql -U root -d ny_taxi
```

#### Using pgcli (Better UX)

Install pgcli:
```bash
pip install pgcli
```

Connect:
```bash
pgcli -h localhost -U root -d ny_taxi
```

#### Using DBeaver or Other Tools

Connection details:
- **Host:** localhost
- **Port:** 5432
- **Database:** ny_taxi
- **Username:** root
- **Password:** root

### Accessing pgAdmin

1. Open browser: `http://localhost:8085`
2. Login with:
   - **Email:** admin@admin.com
   - **Password:** root

3. Add server:
   - Right-click "Servers" → "Register" → "Server"
   - **Name:** pgdatabase
   - **Host:** pgdatabase
   - **Port:** 5432
   - **Username:** root
   - **Password:** root

## Data Sources

### Green Taxi Trip Data

**URL Pattern:**
```
https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_YYYY-MM.parquet
```

**Example:**
```
https://d37ci6vzurychx.cloudfront.net/trip-data/green_tripdata_2025-11.parquet
```

**Data Format:** Parquet (compressed columnar format)

**Available Data:** 2013-present (monthly files)

### Yellow Taxi Trip Data

**URL Pattern:**
```
https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_YYYY-MM.csv.gz
```

**Example:**
```
https://github.com/DataTalksClub/nyc-tlc-data/releases/download/yellow/yellow_tripdata_2024-12.csv.gz
```

**Data Format:** CSV (gzip compressed)

### Taxi Zone Lookup Table

**URL:**
```
https://github.com/DataTalksClub/nyc-tlc-data/releases/download/misc/taxi_zone_lookup.csv
```

**Description:** Maps LocationID to taxi zones (Manhattan, Brooklyn, Queens, Bronx, Staten Island)

**Size:** ~265 zones with geographic information

## Configuration

### Environment Variables

All configuration is handled via command-line options. See the ingestion command examples above.

### Database Credentials

**Default credentials (change in docker-compose.yml):**
- Username: `root`
- Password: `root`
- Database: `ny_taxi`
- Port: `5432`

### Chunking

Control memory usage with `--chunksize` (default: 100,000 rows):

```bash
docker compose run --rm ingest_data_service \
  --data-type green \
  --year 2025 \
  --month 11 \
  --pg-host pgdatabase \
  --chunksize 50000  # Lower for limited RAM
```

## Supported Taxi Data

### Green Taxi Fields

| Field | Type | Description |
|-------|------|-------------|
| VendorID | Int64 | A code assigned to the provider |
| tpep_pickup_datetime | datetime | Trip pickup time |
| tpep_dropoff_datetime | datetime | Trip dropoff time |
| passenger_count | Int64 | Number of passengers |
| trip_distance | float64 | Distance in miles |
| RatecodeID | Int64 | Rate code |
| store_and_fwd_flag | string | Y/N flag for store and forward |
| PULocationID | Int64 | Pickup location ID |
| DOLocationID | Int64 | Dropoff location ID |
| payment_type | Int64 | Payment method (1=Credit, 2=Cash) |
| fare_amount | float64 | Fare amount |
| extra | float64 | Extra charges |
| mta_tax | float64 | MTA tax |
| tip_amount | float64 | Tip amount |
| tolls_amount | float64 | Toll amount |
| improvement_surcharge | float64 | Improvement surcharge |
| total_amount | float64 | Total amount |
| congestion_surcharge | float64 | Congestion surcharge |

### Taxi Zone Lookup Fields

| Field | Type | Description |
|-------|------|-------------|
| LocationID | int | Zone ID |
| Borough | string | Taxi zone borough |
| Zone | string | Zone name |
| service_zone | string | Service area type |

## Database Schema

### Table: green_taxi_data (or custom name)

```sql
CREATE TABLE green_taxi_data (
  index BIGINT,
  VendorID BIGINT,
  tpep_pickup_datetime TIMESTAMP,
  tpep_dropoff_datetime TIMESTAMP,
  passenger_count BIGINT,
  trip_distance DOUBLE PRECISION,
  ...
);
```

### Table: taxi_zone_lookup

```sql
CREATE TABLE taxi_zone_lookup (
  index BIGINT,
  LocationID BIGINT,
  Borough VARCHAR,
  Zone VARCHAR,
  service_zone VARCHAR
);
```

## Troubleshooting

### Port Already in Use

If ports 5432 or 8085 are in use:

**Option 1: Use different ports**
Edit `docker-compose.yml`:
```yaml
ports:
  - "5433:5432"  # PostgreSQL on 5433
  - "8086:80"    # pgAdmin on 8086
```

**Option 2: Kill existing service**
```bash
# Find what's using the port
lsof -i :5432

# Kill the process
kill -9 <PID>
```

### Connection Refused

```bash
# Ensure PostgreSQL is running
docker compose ps

# Check logs
docker compose logs pgdatabase

# Restart services
docker compose restart
```

### Out of Memory During Ingestion

Lower the chunk size:
```bash
docker compose run --rm ingest_data_service \
  --data-type green \
  --year 2025 \
  --month 11 \
  --pg-host pgdatabase \
  --chunksize 10000  # Smaller chunks
```

### Data Not Appearing in Database

1. Check ingestion logs:
```bash
docker compose logs ingest_data_service
```

2. Verify table was created:
```bash
docker exec -it pgdatabase psql -U root -d ny_taxi -c "\dt"
```

3. Check row count:
```bash
docker exec -it pgdatabase psql -U root -d ny_taxi -c "SELECT COUNT(*) FROM green_taxi_data;"
```

### Network Issues

Ensure correct hostname in connection string:
- From host machine: `localhost`
- From Docker container: `pgdatabase` (service name)

## Development

### Local Python Setup

```bash
# Install uv package manager
pip install uv

# Install dependencies
uv sync

# Run ingestion script locally (requires local PostgreSQL)
python ingest_data.py --help

python ingest_data.py \
  --pg-host localhost \
  --pg-user root \
  --pg-pass root \
  --data-type green \
  --year 2025 \
  --month 11
```

### Jupyter Notebooks

Access Jupyter notebooks in the pipeline directory:
- `homework.ipynb` - Data analysis exercises
- `Notebook.ipynb` - Additional analysis and exploration

### Building Custom Images

```bash
# Rebuild after code changes
docker compose build

# Rebuild without cache
docker compose build --no-cache
```

### Code Structure

- **ingest_data.py** - Main ingestion script with Click CLI
- **pipeline.py** - Pipeline configuration
- **main.py** - Supporting pipeline logic
- **pyproject.toml** - Python dependencies

## License

This project is part of a Docker workshop for educational purposes.

## Support

For issues or questions:
1. Check the Troubleshooting section above
2. Review Docker and PostgreSQL documentation
3. Check NYC TLC data availability at https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page

## References

- [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)
- [DataTalks Club NYC TLC Data Repository](https://github.com/DataTalksClub/nyc-tlc-data)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)
- [pandas Documentation](https://pandas.pydata.org/)

---

**Last Updated:** January 2026
