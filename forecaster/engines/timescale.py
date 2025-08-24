import os
import time
import shutil
import subprocess
import logging
from urllib.parse import urlparse, urlunparse

logger = logging.getLogger(__name__)


def _run_cmd(cmd, check=True, timeout=None):
    """Run a subprocess command, capture output, and raise RuntimeError with details on failure."""
    logger.debug("Running command: %s", cmd)
    try:
        proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    except subprocess.SubprocessError as e:
        logger.exception("Failed to run command: %s", cmd)
        raise RuntimeError(f"Failed to run command {cmd}: {e}")
    if check and proc.returncode != 0:
        logger.error("Command failed (%s): %s", proc.returncode, proc.stderr.strip())
        raise RuntimeError(f"Command {cmd} failed: {proc.stderr.strip()}")
    return proc


class restore_subset_pg:
    @staticmethod
    def prepare_subset(dump_path, mb):
        # simplest path for MVP: copy dump and truncate to ~N MB
        if not os.path.exists(dump_path):
            raise FileNotFoundError(f"dump_path does not exist: {dump_path}")
        tmp = f"/tmp/pg_subset_{int(time.time()*1000)}.dump"
        shutil.copy2(dump_path, tmp)
        with open(tmp, "rb+") as f:
            f.truncate(int(mb * 1_000_000))
        logger.info("Prepared subset dump %s (approx %s MB)", tmp, mb)
        return tmp

    @staticmethod
    def restore(subset_dump, pg_uri):
        """
        Restore the subset dump into a freshly created database.

        - pg_uri: expected to be a libpq-style URI, e.g. postgres://user:pw@host:5432/postgres
        - creates a new DB named bench_<ts>
        - constructs a new URI pointing to the new DB and calls pg_restore -d <new_uri> <dump>
        """
        parsed = urlparse(pg_uri)
        # create a unique db name
        dbname = f"bench_{int(time.time())}"

        # Connect to the server using the provided URI and run CREATE DATABASE
        create_sql = f"CREATE DATABASE {dbname};"
        try:
            _run_cmd(["psql", pg_uri, "-c", create_sql])
        except RuntimeError as e:
            logger.exception("Failed to create database %s", dbname)
            raise

        # Build a new URI that points to the newly created database
        new_path = f"/{dbname}"
        new_uri = urlunparse((parsed.scheme, parsed.netloc, new_path, parsed.params, parsed.query, parsed.fragment))

        # Restore the dump into the new database using pg_restore
        try:
            _run_cmd(["pg_restore", "-d", new_uri, subset_dump])
        except RuntimeError:
            logger.exception("pg_restore failed for %s into %s", subset_dump, new_uri)
            raise
        logger.info("Restore completed into database %s", dbname)


def ready_probe_pg(pg_uri, max_attempts=30, delay=2):
    """
    Probe the Postgres/Timescale server until a trivial query succeeds.

    Parameters:
    - pg_uri: connection URI
    - max_attempts: number of retries (tests can reduce this)
    - delay: seconds between attempts
    """
    for attempt in range(1, max_attempts + 1):
        try:
            _run_cmd(["psql", pg_uri, "-c", "SELECT 1;"], check=True)
            logger.info("ready_probe_pg: success on attempt %d", attempt)
            return True
        except RuntimeError:
            logger.debug("ready_probe_pg: attempt %d failed, retrying after %s seconds", attempt, delay)
            time.sleep(delay)
    raise RuntimeError("Timescale restore not ready after waiting")