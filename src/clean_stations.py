import pandas as pd
from pathlib import Path

# Data paths
ROOT = Path(__file__).resolve().parent.parent

RAW_DATA = ROOT / "data" / "raw"
PROCESSED_DATA = ROOT / "data" / "processed"


def clean_stations():
    """Clean railway stations data."""

    stations = pd.read_csv(
        RAW_DATA / "gares-de-voyageurs.csv",
        sep=None,
        engine="python",
        encoding="utf-8-sig",
        dtype=str
    )

    # Clean column names
    stations.columns = stations.columns.str.replace(
        "\ufeff", "", regex=False
    ).str.strip()

    # Select required columns
    stations = stations[[
        "Nom_Gare",
        "Code_UIC",
        "Code commune",
        "Position géographique"
    ]].copy()

    # Standardize column names
    stations = stations.rename(columns={
        "Nom_Gare": "station_name",
        "Code_UIC": "uic_code",
        "Code commune": "insee_code",
        "Position géographique": "coordinates"
    })

    # Standardize identifiers
    stations["uic_code"] = stations["uic_code"].str.strip()
    stations["insee_code"] = stations["insee_code"].str.strip().str.zfill(5)

    # Split multiple UIC codes
    stations["uic_code"] = stations["uic_code"].str.split(";")
    stations = stations.explode("uic_code", ignore_index=True)
    stations["uic_code"] = stations["uic_code"].str.strip()

    return stations


def main():
    PROCESSED_DATA.mkdir(parents=True, exist_ok=True)

    stations = clean_stations()

    stations.to_csv(
        PROCESSED_DATA / "stations_clean.csv",
        index=False
    )

    print("Stations:", stations.shape)

    print("Non-standard UIC codes:",
          (~stations["uic_code"].str.fullmatch(r"\d{8}", na=False)).sum())

    print("Duplicate UIC codes:",
      stations["uic_code"].duplicated().sum())

    print("Stations data cleaning completed successfully.")


if __name__ == "__main__":
    main()