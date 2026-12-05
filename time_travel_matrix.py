# Made by José Miguel Santos Roldán, November 2026.
# TFG - Bachelor Thesis
# Ambulance location problem in the Community of Madrid. 

# Importing libraries
import os  # To access system files
import time  # Used to measure time for the requests (timeout)

import geopandas as gpd  # Used to load GeoDataFrames with the census areas
import numpy as np  # Used in the calculation of the matrix
import pandas as pd  # Used to load DataFrames
import requests  # OSRM data is obtained by requests

# What municipalities you want to include? Type them here.
municipalities_list = [
    # Sur
    "Getafe", "Leganés", "Fuenlabrada", "Parla", "Humanes de Madrid",
    "Moraleja de Enmedio", "Pinto", "Valdemoro", "Griñón", "Ciempozuelos",
    "Aranjuez",
    # Suroeste
    "Alcorcón", "Móstoles", "Arroyomolinos", "Navalcarnero", 
    # Noroeste
    "Pozuelo de Alarcón", "Boadilla del Monte", "Rozas de Madrid, Las",
    "Majadahonda", "Villaviciosa de Odón", "Villanueva de la Cañada",
    "Villanueva del Pardillo", "Brunete", "Torrelodones",
    # Este
    "Coslada", "San Fernando de Henares", "Mejorada del Campo",
    "Velilla de San Antonio", "Torrejón de Ardoz", "Alcalá de Henares",
    "Rivas-Vaciamadrid", "Camarma de Esteruelas",  "Arganda del Rey",
    # Norte
    "Alcobendas", "San Sebastián de los Reyes", "Tres Cantos",
    "Colmenar Viejo", "Paracuellos de Jarama", "Cobeña", "Algete",
    "Ajalvir", "Daganzo de Arriba", 
    # Capital
]


# Load demand nodes (census sections) and candidate sites
# usecols: skip the polygon/reprpoint WKT columns (most of the 14 MB); lon/lat are enough for the model
demand = pd.read_csv(
    "data/processed/demand_nodes.csv",
    usecols=["CUSEC", "NMUN", "Total", "lon", "lat"],
    dtype={"CUSEC": str},  # census code: keep as text, it's an ID, not a number
)

# The candidates for bases, obtained by the ETL, are here:
candidates = gpd.read_file("data/processed/candidates.gpkg", layer="candidates")

# Every municipality in the list must exist in both datasets (a typo would silently drop it)
missing_demand = set(municipalities_list) - set(demand["NMUN"])
missing_cand = set(municipalities_list) - set(candidates["municipality"])
assert not missing_demand, f"not in demand_nodes: {missing_demand}"
assert not missing_cand, f"not in candidates: {missing_cand}"

demand = demand[demand["NMUN"].isin(municipalities_list)].reset_index(drop=True)
candidates = candidates[candidates["municipality"].isin(municipalities_list)].reset_index(drop=True)

# Demand as GeoDataFrame too (same CRS as candidates), handy for plots and nearest-node lookups
demand = gpd.GeoDataFrame(demand, geometry=gpd.points_from_xy(demand["lon"], demand["lat"]), crs="EPSG:4326")

print(f"Demand nodes: {len(demand)} sections, {demand['Total'].sum():,} inhabitants")
print(f"Candidates:   {len(candidates)} sites ({candidates['summa_base'].sum()} current SUMMA bases)")

assert demand["lon"].between(-4.7, -3.0).all() and demand["lat"].between(39.8, 41.2).all(), \
    "nodos_df no está en lon/lat (WGS84)"
assert candidates["lon"].between(-4.7, -3.0).all() and candidates["lat"].between(39.8, 41.2).all(), \
    "bases_df no está en lon/lat (WGS84)"

# t_ij: Travel time matrix (road network, OSRM car profile, free-flow: no traffic)
OSRM_URL = "https://router.project-osrm.org/table/v1/driving"
BLOCK = 50          # 50 sources + 50 destinations = 100 coords/request (public server rejects more: "TooBig")
PAUSE_S = 1.0       # public server policy: max ~1 request/second
MAX_SNAP_M = 500    # warn if a point is snapped more than this far from a road
CACHE = "data/processed/travel_times_osrm.csv"


def _coords(df: pd.DataFrame) -> list[str]:
    """OSRM wants 'lon,lat' (that order!), 6 decimals ~ 0.1 m."""
    return [f"{lon:.6f},{lat:.6f}" for lon, lat in zip(df["lon"], df["lat"])]


def _osrm_block(src: list[str], dst: list[str], session: requests.Session,
                retries: int = 4) -> tuple[np.ndarray, float]:
    """One /table request: len(src) x len(dst) durations in minutes + the largest snap distance (m)."""
    # Sources and destinations go in the same coordinate list; sources/destinations select them by position
    url = (
        f"{OSRM_URL}/{';'.join(src + dst)}"
        f"?sources={';'.join(map(str, range(len(src))))}"
        f"&destinations={';'.join(map(str, range(len(src), len(src) + len(dst))))}"
        f"&annotations=duration"
    )
    for attempt in range(retries):
        try:
            r = session.get(url, timeout=60)
        except requests.RequestException:
            time.sleep(2 ** attempt)  # network hiccup: exponential backoff 1, 2, 4... s
            continue
        if r.status_code == 429 or r.status_code >= 500:  # rate-limited / server busy: back off and retry
            time.sleep(2 ** attempt)
            continue
        data = r.json()
        if data.get("code") != "Ok":
            raise RuntimeError(f"OSRM error: {data}")
        snap = max(w["distance"] for w in data["sources"] + data["destinations"])
        # Unroutable pairs come back as null -> NaN thanks to dtype=float
        return np.array(data["durations"], dtype=float) / 60.0, snap
    raise RuntimeError(f"OSRM failed after {retries} retries (last HTTP {r.status_code})")


def osrm_matrix(origins: pd.DataFrame, dests: pd.DataFrame) -> pd.DataFrame:
    """Full |I| x |J| matrix (minutes), tiling BOTH axes in BLOCK x BLOCK requests."""
    src_all, dst_all = _coords(origins), _coords(dests)
    out = np.full((len(src_all), len(dst_all)), np.nan)
    n_req = -(-len(src_all) // BLOCK) * -(-len(dst_all) // BLOCK)  # ceil * ceil
    worst_snap, done = 0.0, 0
    with requests.Session() as s:  # reuses the TCP connection across requests
        for i0 in range(0, len(src_all), BLOCK):
            for j0 in range(0, len(dst_all), BLOCK):
                block, snap = _osrm_block(src_all[i0:i0 + BLOCK], dst_all[j0:j0 + BLOCK], s)
                out[i0:i0 + BLOCK, j0:j0 + BLOCK] = block
                worst_snap = max(worst_snap, snap)
                done += 1
                time.sleep(PAUSE_S)
            print(f"{done}/{n_req} requests done")
    if worst_snap > MAX_SNAP_M:
        print(f"Warning: some point was snapped {worst_snap:.0f} m away from the nearest road")
    return pd.DataFrame(out, index=origins["site_id"].tolist(), columns=dests["CUSEC"].tolist())


# Reuse the cache if it contains every current base and centroid (a superset is fine: we just slice it)
site_ids, cusecs = candidates["site_id"].tolist(), demand["CUSEC"].tolist()
cached = pd.read_csv(CACHE, index_col=0) if os.path.exists(CACHE) else None
if cached is not None and set(site_ids) <= set(cached.index) and set(cusecs) <= set(cached.columns):
    travel_times = cached.loc[site_ids, cusecs]
    print("Travel times loaded from cache")
else:
    travel_times = osrm_matrix(candidates, demand)  # ~10-15 min for ~600 requests
    travel_times.to_csv(CACHE)

assert travel_times.notna().all().all(), "some base-centroid pairs are unroutable (NaN)"
print(f"t_ij: {travel_times.shape}, median {np.median(travel_times):.1f} min, max {travel_times.max().max():.1f} min")