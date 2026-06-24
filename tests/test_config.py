"""
tests/test_config.py
--------------------
Tests for the config module.
"""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from config import cfg, get_logger
from pathlib import Path


def test_root_dir_is_path():
    assert isinstance(cfg.ROOT_DIR, Path)

def test_root_dir_exists():
    assert cfg.ROOT_DIR.exists()

def test_db_path_is_path():
    assert isinstance(cfg.DB_PATH, Path)

def test_dash_port_is_int():
    assert isinstance(cfg.DASH_PORT, int)
    assert 1024 <= cfg.DASH_PORT <= 65535

def test_dash_debug_is_bool():
    assert isinstance(cfg.DASH_DEBUG, bool)

def test_logger_returns_logger():
    import logging
    logger = get_logger("test")
    assert isinstance(logger, logging.Logger)

def test_log_dir_created():
    get_logger("test_dir_creation")
    assert cfg.LOGS_DIR.exists()
