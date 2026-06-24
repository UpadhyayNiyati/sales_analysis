"""
config.py
---------
Single source of truth for all paths, settings and environment variables.
Every other script imports from here — nothing is hard-coded elsewhere.

Usage:
    from config import cfg
    print(cfg.DB_PATH)
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Load .env if present (silently ignored if missing)
load_dotenv()

# ── Project root = directory containing this file ──────────────────────────────
ROOT_DIR = Path(__file__).parent.resolve()


class Config:
    """Central configuration.  All values can be overridden via .env."""

    # ── Paths ──────────────────────────────────────────────────────────────────
    ROOT_DIR: Path = ROOT_DIR

    DB_PATH: Path = Path(
        os.getenv("DB_PATH") or ROOT_DIR / "superstore.db"
    )
    RAW_DATA_PATH: Path = Path(
        os.getenv("RAW_DATA_PATH") or ROOT_DIR / "data" / "raw" / "Sample - Superstore.csv"
    )
    PROCESSED_DATA_PATH: Path = Path(
        os.getenv("PROCESSED_DATA_PATH") or ROOT_DIR / "data" / "processed" / "Cleaned_Superstore.csv"
    )
    VISUALS_DIR: Path = Path(
        os.getenv("VISUALS_DIR") or ROOT_DIR / "data" / "visuals"
    )
    LOGS_DIR: Path = ROOT_DIR / "logs"

    # ── Dashboard server ───────────────────────────────────────────────────────
    DASH_HOST: str  = os.getenv("DASH_HOST", "127.0.0.1")
    DASH_PORT: int  = int(os.getenv("DASH_PORT", "8050"))
    DASH_DEBUG: bool = os.getenv("DASH_DEBUG", "false").lower() == "true"

    # ── Logging ────────────────────────────────────────────────────────────────
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO").upper()
    LOG_FILE: Path = Path(os.getenv("LOG_FILE") or ROOT_DIR / "logs" / "pipeline.log")


cfg = Config()


def get_logger(name: str) -> logging.Logger:
    """
    Return a logger that writes to both console and a rotating log file.
    Call once per module:  logger = get_logger(__name__)
    """
    cfg.LOGS_DIR.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)
    if logger.handlers:          # avoid duplicate handlers on re-import
        return logger

    logger.setLevel(cfg.LOG_LEVEL)
    fmt = logging.Formatter(
        "%(asctime)s  %(levelname)-8s  %(name)s  %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console handler
    ch = logging.StreamHandler()
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    # File handler
    try:
        from logging.handlers import RotatingFileHandler
        fh = RotatingFileHandler(
            cfg.LOG_FILE, maxBytes=5 * 1024 * 1024, backupCount=3, encoding="utf-8"
        )
        fh.setFormatter(fmt)
        logger.addHandler(fh)
    except OSError:
        logger.warning("Could not open log file %s — file logging disabled.", cfg.LOG_FILE)

    return logger
