#!/bin/bash

# Spin up InfluxDB via Docker
docker run -d -p 8086:8086 --name influx-demo influxdb:2.0

# Wait for startup
sleep 10

# Setup Influx (replace with your setup commands; e.g., create bucket, write data)
# influx setup --org demo --bucket demo --username admin --password admin --host http://localhost:8086 --force

# Take a small backup
# influx backup /path/to/backups/demo --bucket demo

# Run the forecaster (as in example)
python -m forecaster.cli \
  --engine influx \
  --backup-path ./backups/2025-08-24 \
  --bench-sizes 50MB,150MB,300MB \
  --target-size 1500MB \
  --tmp-restore-uri http://localhost:8086 \
  --tmp-restore-bucket-prefix bench_ \
  --out forecast.json