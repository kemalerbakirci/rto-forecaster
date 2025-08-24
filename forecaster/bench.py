import time
from .engines.influx import restore_subset_influx, ready_probe_influx
from .engines.timescale import restore_subset_pg, ready_probe_pg

def run_benchmarks(engine, backup_path, bench_sizes_mb,
                   influx_uri=None, bucket_prefix="bench_", pg_uri=None):
    results = []
    for i,mb in enumerate(bench_sizes_mb, 1):
        t0 = time.time()
        if engine=="influx":
            tmp_bucket = f"{bucket_prefix}{int(t0)}_{i}"
            subset_dir = restore_subset_influx.prepare_subset(backup_path, mb)
            restore_subset_influx.restore(subset_dir, influx_uri, tmp_bucket)
            ready_probe_influx(influx_uri, tmp_bucket)   # poll a simple query
        else:
            subset_dump = restore_subset_pg.prepare_subset(backup_path, mb)
            restore_subset_pg.restore(subset_dump, pg_uri)
            ready_probe_pg(pg_uri)                       # poll a simple query
        elapsed = time.time() - t0
        results.append({"mb": float(mb), "seconds": float(elapsed)})
    return results