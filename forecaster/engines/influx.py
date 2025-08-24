import os, shutil, subprocess, time, json, glob

class restore_subset_influx:
    @staticmethod
    def prepare_subset(backup_path, mb):
        # naive subset: copy first N MB of files into a temp dir
        # (for MVP, just copy first K files until size >= mb)
        tmp = f"/tmp/influx_subset_{int(time.time()*1000)}"
        os.makedirs(tmp, exist_ok=True)
        total = 0
        for p in sorted(glob.glob(os.path.join(backup_path, "**"), recursive=True)):
            if os.path.isfile(p):
                size = os.path.getsize(p)
                shutil.copy2(p, os.path.join(tmp, os.path.basename(p)))
                total += size/1_000_000
                if total >= mb: break
        return tmp

    @staticmethod
    def restore(subset_dir, influx_uri, new_bucket):
        # assumes 'influx' CLI is logged in and $INFLUX_TOKEN set
        # restore requires new bucket name; use --new-bucket
        cmd = ["influx","restore","--full","--bucket", new_bucket, subset_dir]
        subprocess.check_call(cmd, env=os.environ.copy())

def ready_probe_influx(influx_uri, bucket):
    # simple readiness: query last point count; retry a few times
    for _ in range(30):
        try:
            cmd = ["influx","query",
                   f'from(bucket:"{bucket}") |> range(start:-1y) |> limit(n:1)']
            subprocess.check_output(cmd, stderr=subprocess.STDOUT)
            return True
        except subprocess.CalledProcessError:
            time.sleep(2)
    raise RuntimeError("Influx restore not ready after waiting")