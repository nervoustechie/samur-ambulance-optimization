# Made by José Miguel Santos Roldán, November 2026.
# TFG - Bachelor Thesis
# Ambulance location problem in the Community of Madrid.

"""Load candidates, demand nodes and the OSRM travel time matrix, aligned by ID."""

from pathlib import Path

import geopandas as gpd
import pandas as pd

# Resolved from this file, not the cwd, so it works from any notebook location
DATA_DIR = Path(__file__).resolve().parent / "data" / "processed"


def load_model_data(
    data_dir: Path = DATA_DIR,
) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame, pd.DataFrame]:
    """Return (candidates, demand, travel_times) for the optimization models.

    travel_times[i, j] is minutes from candidate site i to census section j.
    Candidates and demand are filtered to the IDs in the matrix and put in its
    order, so row k of `candidates` <-> row k of `travel_times`, and row k of
    `demand` <-> column k of `travel_times`.
    """
    # Rows = site_id, columns = CUSEC; force both to str so they match the other files
    travel_times = pd.read_csv(data_dir / "travel_times_osrm.csv", index_col=0)
    travel_times.index = travel_times.index.astype(str)
    travel_times.columns = travel_times.columns.astype(str)

    candidates = gpd.read_file(data_dir / "candidates.gpkg", layer="candidates")

    # Skip the polygon/reprpoint WKT columns (most of the file); lon/lat are enough
    demand = pd.read_csv(
        data_dir / "demand_nodes.csv",
        usecols=["CUSEC", "NMUN", "Total", "lon", "lat"],
        dtype={"CUSEC": str},
    )
    # Same CRS as candidates (WGS84), so both can go on one map
    demand = gpd.GeoDataFrame(
        demand, geometry=gpd.points_from_xy(demand["lon"], demand["lat"]), crs="EPSG:4326"
    )

    # Duplicated IDs would make .loc below return extra rows and break the alignment
    for name, ids in (("site_id", candidates["site_id"]), ("CUSEC", demand["CUSEC"])):
        if ids.duplicated().any():
            raise ValueError(f"Duplicated {name} values: {ids[ids.duplicated()].unique()[:5]}")

    # The matrix only covers the municipalities chosen in time_travel_matrix.py:
    # .loc filters to those IDs AND reorders to the matrix order (KeyError if one is missing)
    candidates = candidates.set_index("site_id").loc[travel_times.index].reset_index()
    demand = demand.set_index("CUSEC").loc[travel_times.columns].reset_index()

    if travel_times.isna().any().any():
        raise ValueError("travel_times has unroutable (NaN) pairs")

    return candidates, demand, travel_times
