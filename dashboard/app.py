import sys
import pandas as pd
from pathlib import Path
from flask import Flask, render_template, request, abort

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(0, str(ROOT))

from src.accessibility import load_data, find_accessible_destinations

app = Flask(__name__)

DEFAULT_DATE = "2026-12-10"
ORIGIN_UIC = "87581009"
MAX_DURATION = 360

railway, service_dates = load_data()

MIN_DATE = service_dates["date"].min().strftime("%Y-%m-%d")
MAX_DATE = service_dates["date"].max().strftime("%Y-%m-%d")

municipalities = pd.read_csv(
    ROOT / "data/processed/postal_codes_clean.csv",
    dtype=str
)

municipalities = municipalities[
    ["insee_code", "municipality"]
].drop_duplicates(subset="insee_code")

origin = railway.loc[
    railway["uic_code"] == ORIGIN_UIC,
    ["stop_lat", "stop_lon"]
].dropna().iloc[0].tolist()


@app.route("/")
def index():
    travel_date = request.args.get("date", DEFAULT_DATE)

    try:
        travel_date = pd.Timestamp(travel_date).strftime("%Y-%m-%d")
    except (ValueError, TypeError):
        abort(400, "Invalid travel date.")

    if not MIN_DATE <= travel_date <= MAX_DATE:
        abort(400, "Travel date is outside the GTFS coverage.")

    results = find_accessible_destinations(
        railway,
        service_dates,
        travel_date,
        MAX_DURATION,
        ORIGIN_UIC
    )

    results = results.merge(
        municipalities,
        on="insee_code",
        how="left"
    )

    results = (
        results.sort_values("duration_minutes")
        .drop_duplicates(subset="insee_code")
    )

    results = results[results["insee_code"] != "33063"].copy()

    results["municipality"] = (
        results["municipality"]
        .str.title()
        .fillna(results["station_name"])
    )

    destinations = results[[
        "municipality",
        "station_name",
        "stop_lat",
        "stop_lon",
        "duration_minutes"
    ]].dropna().to_dict(orient="records")

    return render_template(
        "index.html",
        destinations=destinations,
        origin=origin,
        travel_date=travel_date,
        min_date=MIN_DATE,
        max_date=MAX_DATE,
        max_duration=MAX_DURATION
    )


if __name__ == "__main__":
    app.run()