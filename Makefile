install:
	pip install -e .

test:
	python -m forecaster.cli --help

clean:
	rm -rf __pycache__ /tmp/influx_subset_* /tmp/pg_subset_*