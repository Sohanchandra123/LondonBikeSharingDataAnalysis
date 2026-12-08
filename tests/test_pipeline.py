import pandas as pd
import pytest

from bike_etl.pipeline import COLUMN_MAP, SchemaError, extract, load, transform


@pytest.fixture
def raw() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "timestamp": ["2015-01-04 00:00:00", "2015-07-09 17:00:00", "2016-02-01 08:00:00"],
            "cnt": [182, 7860, 3200],
            "t1": [3.0, 24.0, 5.5],
            "t2": [2.0, 24.0, 2.0],
            "hum": [93.0, 40.0, 81.5],
            "wind_speed": [6.0, 15.0, 22.0],
            "weather_code": [3.0, 1.0, 26.0],
            "is_holiday": [0.0, 0.0, 1.0],
            "is_weekend": [1.0, 0.0, 0.0],
            "season": [3.0, 1.0, 3.0],
        }
    )


def test_columns_are_renamed_in_order(raw):
    out = transform(raw)
    assert list(out.columns) == list(COLUMN_MAP.values())


def test_humidity_is_scaled_to_fraction(raw):
    out = transform(raw)
    assert out["humidity_percent"].tolist() == pytest.approx([0.93, 0.40, 0.815])


def test_codes_are_decoded(raw):
    out = transform(raw)
    assert out["season"].tolist() == ["winter", "summer", "winter"]
    assert out["weather"].tolist() == ["Broken clouds", "Clear", "Snowfall"]


def test_flags_and_time_types(raw):
    out = transform(raw)
    assert pd.api.types.is_datetime64_any_dtype(out["time"])
    assert out["is_holiday"].tolist() == [False, False, True]
    assert out["is_weekend"].tolist() == [True, False, False]


def test_input_is_not_mutated(raw):
    before = raw.copy()
    transform(raw)
    pd.testing.assert_frame_equal(raw, before)


def test_missing_columns_raise(raw):
    with pytest.raises(SchemaError, match="cnt"):
        transform(raw.drop(columns=["cnt"]))


def test_round_trip_csv_to_excel(raw, tmp_path):
    src = tmp_path / "london_merged.csv"
    raw.to_csv(src, index=False)
    out = load(transform(extract(src)), tmp_path / "out" / "bikes.xlsx")
    written = pd.read_excel(out, sheet_name="Data")
    assert len(written) == 3
    assert written.loc[1, "count"] == 7860
