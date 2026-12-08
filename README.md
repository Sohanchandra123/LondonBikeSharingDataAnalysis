# London Bike Sharing — Python ETL + Tableau Dashboard

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-150458?logo=pandas&logoColor=white)
![Tableau](https://img.shields.io/badge/Tableau-E97627?logo=tableau&logoColor=white)
![CI](https://github.com/Sohanchandra123/LondonBikeSharingDataAnalysis/actions/workflows/ci.yml/badge.svg)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

How do weather, season and holidays affect bike-share demand in London? The project pulls **17,414 hourly records (Jan 2015 – Jan 2017)** from the Kaggle API, cleans them with a tested Python ETL pipeline, and visualises demand patterns in an interactive Tableau dashboard.

![London Bike Rides Dashboard](https://github.com/user-attachments/assets/70fb53b6-ee93-4af5-b56b-ad426db641da)

---

## Architecture

```
Kaggle API ──► extract ──► transform ──► load ──► london_bikes_final.xlsx ──► Tableau dashboard
              (zip/CSV)   (rename, map   (Excel,
                           codes, scale)  sheet "Data")
```

## Dashboard features

- **Total rides KPI** for the selected period (e.g. 1.9M rides between 7 Oct and 26 Dec 2015).
- **Moving-average trend** with **user-controlled parameters**: the window length (e.g. 14) and the period (day, week, …).
- **Brush-to-select** on the timeline: drag over a range and every other view updates.
- **Temperature × wind-speed heat map** showing when Londoners actually ride.
- Timeline filter covering Jan 2015 – Jan 2017.

## Key findings

- Demand is strongly **seasonal**: it peaks in July–August and drops through the winter months.
- In the Oct–Dec 2015 window shown, most rides happened at **~10–12 °C with light-to-moderate winds (~7–21 km/h)**. Ridership thins out quickly as it gets colder or windier.
- The 14-day moving average smooths out weekday/weekend noise and exposes the underlying seasonal cycle.

## Data pipeline

The cleaning logic from the original notebook now lives in a reusable, unit-tested module ([`src/bike_etl/pipeline.py`](src/bike_etl/pipeline.py)):

| Step | Transformation |
|------|----------------|
| Rename | `cnt → count`, `t1 → temp_real_C`, `t2 → temp_feels_like_C`, `hum → humidity_percent`, … |
| Scale | Humidity converted from 0–100 to a 0–1 fraction (Tableau percentage formatting) |
| Decode | `season` 0–3 → *spring / summer / autumn / winter* |
| Decode | `weather_code` → *Clear, Scattered clouds, Broken clouds, Cloudy, Rain, Rain with thunderstorm, Snowfall* |
| Load | Writes `london_bikes_final.xlsx` (sheet `Data`) for Tableau |

## Quick start

```bash
git clone https://github.com/Sohanchandra123/LondonBikeSharingDataAnalysis.git
cd LondonBikeSharingDataAnalysis
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Kaggle credentials: https://www.kaggle.com/docs/api
export KAGGLE_USERNAME=... KAGGLE_KEY=...

bike-etl --output london_bikes_final.xlsx   # download → clean → export
pytest                                      # run the unit tests
```

Then open `London Bike Rides - Tableau.twbx` in Tableau Public or Desktop.

## Repository structure

```
.
├── src/bike_etl/
│   ├── __init__.py
│   ├── cli.py                 # `bike-etl` command-line entry point
│   └── pipeline.py            # extract / transform / load functions
├── tests/
│   └── test_pipeline.py       # unit tests for every transformation
├── notebooks/
│   └── BikesharingDataAnalysis.ipynb   # original exploratory notebook
├── London Bike Rides - Tableau.twbx    # packaged Tableau workbook
├── pyproject.toml
├── .github/workflows/ci.yml   # lint and tests on every push
└── LICENSE
```

## Skills demonstrated

`ETL design` · `pandas` · `Unit testing (pytest)` · `CI (GitHub Actions)` · `Tableau parameters & actions` · `Time-series smoothing`

## License

[MIT](LICENSE) © Sohan Chandra
