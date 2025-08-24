import pytest
import os
from unittest import mock
import forecaster.engines.timescale as ts


def test_prepare_subset_nonexistent(tmp_path):
    with pytest.raises(FileNotFoundError):
        ts.restore_subset_pg.prepare_subset(str(tmp_path / "nope.dump"), 1)


def test_prepare_subset_truncate(tmp_path):
    # create a source dump of 1MB
    src = tmp_path / "src.dump"
    with open(src, "wb") as f:
        f.write(b"0" * 1_000_000)
    subset = ts.restore_subset_pg.prepare_subset(str(src), 0.5)  # 0.5 MB
    try:
        size = os.path.getsize(subset)
        assert size <= 600_000  # allow some slack
    finally:
        try:
            os.remove(subset)
        except Exception:
            pass


@mock.patch('forecaster.engines.timescale._run_cmd')
def test_restore_success(mock_run):
    # simulate successful create DB and pg_restore
    mock_run.return_value = mock.Mock(returncode=0, stdout="", stderr="")
    # create a fake dump file
    dump = "/tmp/fake.dump"
    with open(dump, "wb") as f:
        f.write(b"0" * 1024)
    try:
        subset = ts.restore_subset_pg.prepare_subset(dump, 0.001)  # small
        ts.restore_subset_pg.restore(subset, "postgres://user:pw@localhost:5432/postgres")
        assert mock_run.call_count >= 2
    finally:
        try:
            os.remove(dump)
        except Exception:
            pass


@mock.patch('forecaster.engines.timescale._run_cmd')
def test_restore_create_db_failure(mock_run):
    # First call (create DB) fails
    mock_run.side_effect = [RuntimeError('create failed')]
    dump = "/tmp/fake.dump"
    with open(dump, "wb") as f:
        f.write(b"0" * 1024)
    try:
        subset = ts.restore_subset_pg.prepare_subset(dump, 0.001)
        with pytest.raises(RuntimeError):
            ts.restore_subset_pg.restore(subset, "postgres://user:pw@localhost:5432/postgres")
    finally:
        try:
            os.remove(dump)
        except Exception:
            pass


@mock.patch('forecaster.engines.timescale._run_cmd')
def test_ready_probe_pg_success(mock_run):
    mock_run.return_value = mock.Mock(returncode=0)
    assert ts.ready_probe_pg("postgres://u:p@h:5432/db", max_attempts=1, delay=0) is True


@mock.patch('forecaster.engines.timescale._run_cmd')
def test_ready_probe_pg_failure(mock_run):
    mock_run.side_effect = RuntimeError('no conn')
    with pytest.raises(RuntimeError):
        ts.ready_probe_pg("postgres://u:p@h:5432/db", max_attempts=2, delay=0)
