
# rto-forecaster

![python](https://img.shields.io/badge/python-3.8%2B-blue)
![license](https://img.shields.io/badge/license-MIT-brightgreen)
![tests](https://img.shields.io/badge/tests-passing-brightgreen)

Restore Time Forecaster — small CLI to measure restore times for database backups and to forecast restore time for larger targets.

Why this project
- Large DB restorations can take hours. Measuring real-world restore time is important for scheduling and SLOs.
- This tool provides a lightweight way to (a) create manageable subsets of backups, (b) restore them to a target engine, (c) measure elapsed time, and (d) fit models to forecast restore time for larger backups.

High-level architecture
- `forecaster.cli` — CLI entrypoint and argument parsing.
- `forecaster.bench` — orchestration: create subsets, perform restores, and measure timings.
- `forecaster.engines.*` — engine-specific helpers (Influx and Timescale). They implement subset creation, restore, and readiness probe.
- `forecaster.model` — small regression fits: linear and power-law. Chooses best model by SSE and returns a forecast.

Repository file map (important files)
- `forecaster/cli.py` — CLI and flow control.
- `forecaster/bench.py` — runs benchmarks and returns [{mb, seconds}, ...].
- `forecaster/model.py` — fitting and forecasting logic.
- `forecaster/engines/influx.py` — Influx-specific restore helpers (calls `influx` CLI).
- `forecaster/engines/timescale.py` — Timescale/Postgres helpers (uses `psql`, `pg_restore`).
- `examples/` — demo shell scripts to spin up Docker containers and run the CLI.

Algorithms
- Linear regression (y = m x + b) using closed-form normal equations.
- Power-law fit (y = a x^b) using log-transform then linear regression on logs.
- Model selection: compare sum of squared errors (SSE) on the sample points and pick the model with smaller SSE.

Detailed prerequisites
- Python 3.8+ (3.10/3.11 recommended)
- If you plan to run real restores:
	- Timescale/Postgres: `psql`, `pg_restore` must be installed and reachable on PATH.
	- Influx: `influx` CLI v2+ must be installed and authenticated (token/ORG). See Influx docs.
- Docker (optional) to run ephemeral test instances locally.

Recommended CLI installs (macOS Homebrew examples)

```bash
# Postgres client tools
brew install libpq
# make psql/pg_restore available in PATH (Homebrew's libpq is not linked by default):
echo 'export PATH="$(brew --prefix libpq)/bin:$PATH"' >> ~/.zshrc

# Influx CLI (v2)
brew install influxdb-cli
```

Security / credentials
- For Influx, set your token in the environment or configure the CLI as documented by Influx. The restore helpers rely on the CLI's authentication.
- For Postgres, use connection URIs (libpq format). Avoid embedding secrets in public repos.

Usage examples

1) Quick help

```bash
python -m forecaster.cli --help
```

2) Timescale example (local Postgres)

```bash
python -m forecaster.cli \
	--engine timescale \
	--backup-path /path/to/dump.dump \
	--bench-sizes 50MB,150MB,300MB \
	--target-size 1500MB \
	--pg-uri "postgres://postgres:pw@localhost:5432/postgres" \
	--out forecast.json
```

3) Influx example (local InfluxDB)

```bash
python -m forecaster.cli \
	--engine influx \
	--backup-path /path/to/influx/backup_dir \
	--bench-sizes 50MB,150MB,300MB \
	--target-size 1500MB \
	--tmp-restore-uri http://localhost:8086 \
	--tmp-restore-bucket-prefix bench_ \
	--out forecast.json
```

Sample output (`forecast.json`)

```json
{
	"engine": "timescale",
	"benchmarks": [
		{"mb": 50.0, "seconds": 12.3},
		{"mb": 150.0, "seconds": 35.7},
		{"mb": 300.0, "seconds": 70.2}
	],
	"models": {"linear": {...}, "power": {...}},
	"best_model": "power",
	"target_mb": 1500.0,
	"forecast_seconds": 335.15
}
```

Troubleshooting and tips
- CLI missing: ensure `psql`, `pg_restore`, or `influx` are installed and in PATH.
- Permission errors while copying dumps: verify you have read access to `--backup-path`.
- Leftover DBs: the Timescale flow creates temporary DBs named `bench_<timestamp>`; clean them up with `DROP DATABASE <name>;` via `psql` if needed.

Quick cleanup commands (example)

```bash
# list bench DBs
psql "postgres://postgres:pw@localhost:5432/postgres" -c "SELECT datname FROM pg_database WHERE datname LIKE 'bench_%';"

# drop a bench DB
psql "postgres://postgres:pw@localhost:5432/postgres" -c "DROP DATABASE IF EXISTS bench_1234567890;"
```

Testing

Run unit tests (the suite uses mocking so no external DBs required):

```bash
PYTHONPATH=. .venv/bin/pytest -q
```

CI and automation
- Recommended: add a GitHub Actions workflow that runs `pytest` on push and pull requests.

Development notes
- Logging: by default the package configures a `forecaster` logger. Increase verbosity during debugging:

```python
import logging
logging.getLogger('forecaster').setLevel(logging.DEBUG)
```

Roadmap / Improvements
- Cleanup temporary resources automatically after a benchmark run.
- Improve subset creation (sample by time series rather than naive truncation).
- Add more robust handling of DB URIs with query params.
- Add end-to-end tests using Docker containers for Influx and Timescale.

Contributing

Contributions welcome. Open an issue or PR. If you open a PR, run the tests locally first.

License

MIT — see `LICENSE` file.
