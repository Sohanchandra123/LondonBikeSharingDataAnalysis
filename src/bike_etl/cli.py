"""Command-line entry point: ``bike-etl --output london_bikes_final.xlsx``."""

from __future__ import annotations

import argparse
import logging

from bike_etl.pipeline import run


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Prepare the London bike-sharing data for Tableau."
    )
    parser.add_argument("--output", default="london_bikes_final.xlsx", help="Excel file to write")
    parser.add_argument(
        "--source",
        default=None,
        help="Local london_merged.csv or zip. Downloads from Kaggle when omitted.",
    )
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    run(args.output, args.source)


if __name__ == "__main__":
    main()
