# Renamed from logging.py to log_config.py to avoid shadowing standard library

import logging
import sys


def get_logger(name: str):
    """
    Returns a structured logger with JSON formatting.
    """
    logger = logging.getLogger(name)
    if not logger.hasHandlers():
        handler = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter(
            '{"time": "%(asctime)s", "level": "%(levelname)s", "name": "%(name)s", "msg": "%(message)s"}'
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(logging.getLevelName("INFO"))
    return logger