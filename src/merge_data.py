import pandas as pd
from pathlib import Path

# Data paths
ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DATA = ROOT / "data" / "processed"


def merge_tourism_postal_codes():
    """Associate tourist points of interest with INSEE codes."""

    tourism = pd.read_csv(
        PROCESSED_DATA / "tourism_clean.csv",
        dtype={"postal_code": str}
    )

    postal_codes = pd.read_csv(
        PROCESSED_DATA / "postal_codes_clean.csv",
        dtype=str
    )

    merged = tourism.merge(
        postal_codes,
        on=["postal_code", "municipality"],
        how="left",
        validate="many_to_one"
    )

    matched = merged["insee_code"].notna().sum()

    print("\n--- Tourism and postal codes ---")
    print("Tourism records:", len(tourism))
    print("Matched records:", matched)
    print("Unmatched records:", len(merged) - matched)
    print(f"Matching rate: {matched / len(tourism):.2%}")

    return merged


def merge_stations_tourism(tourism):
    """Associate railway stations with municipal tourism data."""

    stations = pd.read_csv(
        PROCESSED_DATA / "stations_clean.csv",
        dtype=str
    )

    tourism_by_municipality = (
        tourism.groupby("insee_code")["poi_id"]
        .nunique()
        .reset_index(name="poi_count")
    )

    merged = stations.merge(
        tourism_by_municipality,
        on="insee_code",
        how="left",
        validate="many_to_one"
    )

    merged["poi_count"] = (
        merged["poi_count"].fillna(0).astype(int)
    )

    print("\n--- Stations and tourism ---")
    print("Station records:", len(merged))
    print("Station records with tourist POIs:",
          (merged["poi_count"] > 0).sum())

    return merged


def merge_stops_stations(stations):
    """Associate GTFS stops with railway station information."""

    stops = pd.read_csv(
        PROCESSED_DATA / "stops_clean.csv",
        dtype={
            "stop_id": str,
            "parent_station": str
        }
    )

    # Identify parent stations
    stops["station_id"] = (
        stops["parent_station"].fillna(stops["stop_id"])
    )

    # Extract UIC codes
    stops["uic_code"] = stops["station_id"].str.extract(
        r"(?<!\d)(\d{8})$"
    )

    merged = stops.merge(
        stations,
        on="uic_code",
        how="left",
        validate="many_to_one"
    )

    matched = merged["station_name"].notna().sum()

    print("\n--- Stops and stations ---")
    print("GTFS stops:", len(stops))
    print("Matched stops:", matched)
    print("Unmatched stops:", len(merged) - matched)
    print(f"Matching rate: {matched / len(stops):.2%}")

    return merged


def merge_trips_routes():
    """Retain railway trips only."""

    trips = pd.read_csv(
        PROCESSED_DATA / "trips_clean.csv",
        dtype=str
    )

    routes = pd.read_csv(
        PROCESSED_DATA / "routes_clean.csv",
        dtype={"route_id": str}
    )

    merged = trips.merge(
        routes,
        on="route_id",
        how="inner",
        validate="many_to_one"
    )

    print("\n--- Trips and routes ---")
    print("Total trips:", len(trips))
    print("Railway trips:", len(merged))
    print("Excluded non-railway trips:", len(trips) - len(merged))

    return merged


def merge_stop_times_trips(trips):
    """Associate stop times with railway trips."""

    stop_times = pd.read_csv(
        PROCESSED_DATA / "stop_times_clean.csv",
        dtype={
            "trip_id": str,
            "stop_id": str
        }
    )

    merged = stop_times.merge(
        trips,
        on="trip_id",
        how="inner",
        validate="many_to_one"
    )

    print("\n--- Stop times and railway trips ---")
    print("Total stop times:", len(stop_times))
    print("Railway stop times:", len(merged))
    print("Excluded stop times:", len(stop_times) - len(merged))

    return merged


def merge_stop_times_stops(stop_times, stops):
    """Associate railway schedules with station and tourism data."""

    merged = stop_times.merge(
        stops,
        on="stop_id",
        how="left",
        validate="many_to_one"
    )

    print("\n--- Stop times and stops ---")
    print("Merged stop times:", len(merged))
    print("Unmatched stop IDs:",
          merged["stop_name"].isna().sum())
    print("Missing station information:",
          merged["station_name"].isna().sum())

    return merged


def merge_service_dates(trips):
    """Retain service dates associated with railway trips."""

    calendar_dates = pd.read_csv(
        PROCESSED_DATA / "calendar_dates_clean.csv",
        dtype={"service_id": str}
    )

    calendar_dates["date"] = pd.to_datetime(
        calendar_dates["date"]
    )

    railway_services = trips[["service_id"]].drop_duplicates()

    merged = calendar_dates.merge(
        railway_services,
        on="service_id",
        how="inner",
        validate="many_to_one"
    )

    print("\n--- Railway service dates ---")
    print("Service dates:", len(merged))
    print("First date:", merged["date"].min())
    print("Last date:", merged["date"].max())
    print("Trips without service dates:",
          (~trips["service_id"].isin(merged["service_id"])).sum())

    return merged


def main():
    tourism = merge_tourism_postal_codes()

    stations = merge_stations_tourism(tourism)

    stops = merge_stops_stations(stations)

    trips = merge_trips_routes()

    stop_times = merge_stop_times_trips(trips)

    railway_data = merge_stop_times_stops(stop_times, stops)

    service_dates = merge_service_dates(trips)

    # Export merged datasets
    datasets = {
        "tourism_with_insee": tourism,
        "stations_with_tourism": stations,
        "stops_with_stations": stops,
        "railway_data": railway_data,
        "railway_service_dates": service_dates
    }

    print("\n--- Exported datasets ---")

    for name, df in datasets.items():
        df.to_csv(
            PROCESSED_DATA / f"{name}.csv",
            index=False
        )

        print(f"{name}: {df.shape}")

    print("\nData merging completed successfully.")


if __name__ == "__main__":
    main()