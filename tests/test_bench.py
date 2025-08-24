import os
from unittest import mock
import forecaster.bench as bench


@mock.patch('forecaster.bench.restore_subset_influx')
@mock.patch('forecaster.bench.restore_subset_pg')
@mock.patch('forecaster.bench.ready_probe_influx')
@mock.patch('forecaster.bench.ready_probe_pg')
def test_run_benchmarks_influx(mock_ready_pg, mock_ready_influx, mock_pg_restore, mock_influx_restore):
    # Simulate the influx path: restore_subset_influx.prepare_subset and restore are used
    # Configure the mocked helpers
    mock_influx_restore.prepare_subset.return_value = '/tmp/fake_influx_dir'
    mock_influx_restore.restore.return_value = None
    mock_ready_influx.return_value = True

    results = bench.run_benchmarks(
        engine='influx',
        backup_path='/does/not/matter',
        bench_sizes_mb=[10, 20],
        influx_uri='http://localhost:8086',
        bucket_prefix='bench_',
    )
    assert isinstance(results, list)
    assert all('mb' in r and 'seconds' in r for r in results)


@mock.patch('forecaster.bench.restore_subset_influx')
@mock.patch('forecaster.bench.restore_subset_pg')
@mock.patch('forecaster.bench.ready_probe_influx')
@mock.patch('forecaster.bench.ready_probe_pg')
def test_run_benchmarks_timescale(mock_ready_pg, mock_ready_influx, mock_pg_restore, mock_influx_restore):
    mock_pg_restore.prepare_subset.return_value = '/tmp/fake_pg.dump'
    mock_pg_restore.restore.return_value = None
    mock_ready_pg.return_value = True

    results = bench.run_benchmarks(
        engine='timescale',
        backup_path='/does/not/matter.dump',
        bench_sizes_mb=[5],
        pg_uri='postgres://user:pw@localhost:5432/postgres',
    )
    assert isinstance(results, list)
    assert len(results) == 1
    assert results[0]['mb'] == 5

