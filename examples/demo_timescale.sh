#!/bin/bash

# Spin up TimescaleDB (Docker)
docker run -d -p 5432:5432 --name ts-demo -e POSTGRES_PASSWORD=pw timescale/timescaledb:latest-pg16

# Wait
sleep 10

# Create data and dump (psql commands here)

# Run forecaster
python -m forecaster.cli \
  --engine timescale \
  --backup-path /path/to/dump.dump \
  --bench-sizes 50MB,150MB,300MB \
  --target-size 1500MB \
  --pg-uri "postgres://postgres:pw@localhost:5432/postgres" \
  --out forecast.json