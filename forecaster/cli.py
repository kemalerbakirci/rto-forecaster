import argparse, json, sys
from .bench import run_benchmarks
from .model import fit_and_forecast

def parse_args():
    p = argparse.ArgumentParser("rto-forecaster")
    p.add_argument("--engine", choices=["influx","timescale"], required=True)
    p.add_argument("--backup-path", required=True)
    p.add_argument("--bench-sizes", required=True, help="comma list, e.g. 50MB,150MB,300MB")
    p.add_argument("--target-size", required=True, help="e.g. 1500MB")
    p.add_argument("--tmp-restore-uri", help="Influx base URL")
    p.add_argument("--tmp-restore-bucket-prefix", default="bench_")
    p.add_argument("--pg-uri", help="Postgres/Timescale URI")
    p.add_argument("--out", default="forecast.json")
    return p.parse_args()

def to_mb(s):
    s = s.strip().upper()
    if s.endswith("GB"): return float(s[:-2]) * 1024
    if s.endswith("MB"): return float(s[:-2])
    return float(s) # assume MB

def main():
    args = parse_args()
    bench_sizes = [to_mb(x) for x in args.bench_sizes.split(",")]
    target_mb = to_mb(args.target_size)

    bench = run_benchmarks(
        engine=args.engine,
        backup_path=args.backup_path,
        bench_sizes_mb=bench_sizes,
        influx_uri=args.tmp_restore_uri,  # Fixed typo from scaffold (--tmp-restore-uri)
        bucket_prefix=args.tmp_restore_bucket_prefix,
        pg_uri=args.pg_uri,
    )
    # bench = [{"mb": 50.0, "seconds": 12.3}, ...]

    forecast = fit_and_forecast(bench, target_mb)
    out = {
        "engine": args.engine,
        "benchmarks": bench,
        "models": forecast["models"],
        "best_model": forecast["best_model"],
        "target_mb": target_mb,
        "forecast_seconds": forecast["forecast_seconds"],
    }
    with open(args.out, "w") as f: json.dump(out, f, indent=2)
    print(json.dumps(out, indent=2))

if __name__ == "__main__":
    sys.exit(main())