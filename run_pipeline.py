"""
run_pipeline.py
---------------
Runs the full data pipeline in the correct order:
    1. data_cleaning     – clean raw CSV
    2. data_connection   – load into SQLite
    3. analysis          – print/log analytics
    4. generate_visuals  – export 10 PNG charts

Usage:
    python run_pipeline.py            # run all steps
    python run_pipeline.py --skip-vis # skip chart generation
"""

import sys
import argparse
import time

from config import get_logger

logger = get_logger("pipeline")


def main() -> None:
    parser = argparse.ArgumentParser(description="Superstore data pipeline")
    parser.add_argument("--skip-analysis", action="store_true",
                        help="Skip the console analysis step")
    parser.add_argument("--skip-vis", action="store_true",
                        help="Skip chart generation")
    args = parser.parse_args()

    start = time.perf_counter()
    logger.info("=" * 60)
    logger.info("SUPERSTORE PIPELINE  –  START")
    logger.info("=" * 60)

    # Step 1 – clean
    logger.info("")
    logger.info("STEP 1 / 4  –  Data Cleaning")
    from data.scripts.data_cleaning import clean_data
    clean_data()

    # Step 2 – load
    logger.info("")
    logger.info("STEP 2 / 4  –  Database Load")
    from data.scripts.data_connection import load_data_to_db
    load_data_to_db()

    # Step 3 – analyse
    if not args.skip_analysis:
        logger.info("")
        logger.info("STEP 3 / 4  –  Analysis")
        from data.scripts.analysis import run_analysis
        run_analysis()
    else:
        logger.info("STEP 3 / 4  –  Analysis  [SKIPPED]")

    # Step 4 – visuals
    if not args.skip_vis:
        logger.info("")
        logger.info("STEP 4 / 4  –  Generating Visuals")
        from data.scripts.generate_visuals import generate_charts
        generate_charts()
    else:
        logger.info("STEP 4 / 4  –  Visuals  [SKIPPED]")

    elapsed = time.perf_counter() - start
    logger.info("")
    logger.info("=" * 60)
    logger.info("PIPELINE COMPLETE  in %.1f s", elapsed)
    logger.info("Start the dashboard:  python data/scripts/dashboard.py")
    logger.info("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logger.exception("Pipeline failed: %s", exc)
        sys.exit(1)
