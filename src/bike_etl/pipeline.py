"""Extract, transform and load steps for the London bike-sharing dataset.

Source: https://www.kaggle.com/datasets/hmavrodiev/london-bike-sharing-dataset
"""

from __future__ import annotations

import logging
import tempfile
import zipfile
from pathlib import Path

import pandas as pd

logger = logging.getLogger(__name__)

KAGGLE_DATASET = "hmavrodiev/london-bike-sharing-dataset"
RAW_FILENAME = "london_merged.csv"

COLUMN_MAP: dict[str, str] = {
    "timestamp": "time",
    "cnt": "count",
    "t1": "temp_real_C",
    "t2": "temp_feels_like_C",
    "hum": "humidity_percent",
    "wind_speed": "wind_speed_kph",
    "weather_code": "weather",
    "is_holiday": "is_holiday",
    "is_weekend": "is_weekend",
    "season": "season",
}

SEASON_MAP: dict[int, str] = {0: "spring", 1: "summer", 2: "autumn", 3: "winter"}

WEATHER_MAP: dict[int, str] = {
    1: "Clear",
    2: "Scattered clouds",
    3: "Broken clouds",
    4: "Cloudy",
    7: "Rain",
    10: "Rain with thunderstorm",
    26: "Snowfall",
}


class SchemaError(ValueError):
    """Raised when the raw data does not have the expected columns."""


def extract(source: str | Path | None = None) -> pd.DataFrame:
    """Load the raw hourly data.

    If ``source`` is given it must point to ``london_merged.csv`` (or a zip that
    contains it). Otherwise the dataset is downloaded with the Kaggle API, which
    reads credentials from ``KAGGLE_USERNAME``/``KAGGLE_KEY`` or ``~/.kaggle``.
    """
    if source is not None:
        path = Path(source)
        if path.suffix == ".zip":
            with zipfile.ZipFile(path) as zf, zf.open(RAW_FILENAME) as fh:
                return pd.read_csv(fh)
        return pd.read_csv(path)

    from kaggle.api.kaggle_api_extended import KaggleApi  # optional dependency

    api = KaggleApi()
    api.authenticate()
    with tempfile.TemporaryDirectory() as tmp:
        logger.info("Downloading %s from Kaggle", KAGGLE_DATASET)
        api.dataset_download_files(KAGGLE_DATASET, path=tmp, unzip=True)
        return pd.read_csv(Path(tmp) / RAW_FILENAME)


def _validate(raw: pd.DataFrame) -> None:
    missing = set(COLUMN_MAP) - set(raw.columns)
    if missing:
        raise SchemaError(f"Raw data is missing columns: {sorted(missing)}")


def transform(raw: pd.DataFrame) -> pd.DataFrame:
    """Return a cleaned copy of ``raw`` ready for Tableau.

    * renames columns to human-readable names
    * parses timestamps
    * converts humidity from 0-100 to a 0-1 fraction
    * decodes the numeric season and weather codes into labels
    """
    _validate(raw)
    df = raw.rename(columns=COLUMN_MAP).copy()

    df["time"] = pd.to_datetime(df["time"])
    df["humidity_percent"] = df["humidity_percent"] / 100
    df["season"] = df["season"].astype(int).map(SEASON_MAP)
    df["weather"] = df["weather"].astype(int).map(WEATHER_MAP)
    df["is_holiday"] = df["is_holiday"].astype(bool)
    df["is_weekend"] = df["is_weekend"].astype(bool)

    unknown = df["weather"].isna().sum()
    if unknown:
        logger.warning("%d rows have an unrecognised weather code", unknown)

    return df[list(COLUMN_MAP.values())]


def load(df: pd.DataFrame, output: str | Path) -> Path:
    """Write the cleaned data to an Excel workbook (sheet ``Data``)."""
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    df.to_excel(output, sheet_name="Data", index=False)
    logger.info("Wrote %d rows to %s", len(df), output)
    return output


def run(output: str | Path, source: str | Path | None = None) -> Path:
    """Run the full pipeline and return the output path."""
    return load(transform(extract(source)), output)
