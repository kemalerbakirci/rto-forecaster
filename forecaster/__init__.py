"""forecaster package initialization.

Configure a sensible default logger for the package so modules can use
`logging.getLogger(__name__)` and get output in CLI runs and tests.
"""
import logging


def configure_logging(level=logging.INFO):
	logger = logging.getLogger("forecaster")
	# Avoid adding multiple handlers if configure_logging is called more than once
	if not logger.handlers:
		handler = logging.StreamHandler()
		fmt = logging.Formatter("%(asctime)s %(levelname)s [%(name)s] %(message)s")
		handler.setFormatter(fmt)
		logger.addHandler(handler)
	logger.setLevel(level)


# Configure on import with INFO level by default
configure_logging()

__all__ = []