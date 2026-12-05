from pathlib import Path
import sys
import pandas as pd
import altair as alt
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import json

HERE = Path(__file__).resolve().parent      # .../source-code
ROOT = HERE.parent
CSV_PATH = ROOT / "data" / "processed" / "commutes_clean.csv"
COORDS = ROOT / "data" / "lookups" / "location_coords.csv"
OUT = ROOT / "kmeans_dashboard.html"
HIGHWAYS = ROOT / "data" / "lookups" / "highways.geojson"

USE_BASEMAP = True          # False = plain lat/lon dots (no internet needed)
NEARBY_COUNTIES = [17031, 17043, 17089, 17097, 17111, 17197, 17093, 17037, 17007, 17091, 17063]
# Cook, DuPage, Kane, Lake, McHenry, Will, Kendall, DeKalb, Boone, Kankakee, Grundy
MAP_CENTER = [-88.03, 41.87]   # [lon, lat] of the middle of the map
UIC = (41.8708, -87.6505)      # destination marker
OFFSET = 0.05                  # degrees (~1.4 mi) of random spread so trips from one origin don't stack
CLUSTER_COLORS = ["#1b9e77", "#d95f02", "#7570b3", "#e7298a",
                  "#66a61e", "#e6ab02", "#a6761d", "#666666"]   # Dark2, one per cluster id 0-7
TRIP_MAP_W, TRIP_MAP_H = 640, 560   # bigger trip-level map so individual dots are easier to hover
TRIP_MAP_SCALE = 40000              # higher = more zoomed in

#load data
if not CSV_PATH.exists():
    sys.exit(f"Could not find {CSV_PATH}")
df = pd.read_csv(CSV_PATH)

#coords
if not COORDS.exists():
    sys.exit(f"Could not find {COORDS}")
coords = pd.read_csv(COORDS)

#any location in the data that isn't in the lookup yet (e.g. after a new data sample)
new_locs = sorted(set(df["location_clean"].dropna()) - set(coords["location_clean"]))
if new_locs:
    print("NOT IN lookup file, add them to location_coords.csv:", new_locs)

missing = coords[coords["lat"].isna() | coords["lon"].isna()]["location_clean"].tolist()
if missing:
    print("No coordinates (left off the map, still in other views):", missing)

df = df.merge(coords, on="location_clean", how="left")


# =====================================================================
# K-means: precompute clusterings for k = 2..8 (one column per k).
# The k slider chooses which column every chart reads.
#   - features: distance_miles, duration_minutes, depart hour, plus one-hot
#     weather / mode / day. Scale everything (StandardScaler) first.
# =====================================================================
def add_cluster_columns(df):
    depart = pd.to_datetime(df["depart_time"], format="%H:%M:%S")
    X_num = pd.DataFrame({
        "distance_miles": df["distance_miles"],
        "duration_minutes": df["duration_minutes"],
        "depart_hour": depart.dt.hour + depart.dt.minute / 60,
    })
    X_cat = pd.get_dummies(df[["weather", "mode_of_transportation", "day_of_week"]], dtype=float)
    X = StandardScaler().fit_transform(pd.concat([X_num, X_cat], axis=1))
    for k in range(2, 9):
        labels = KMeans(n_clusters=k, n_init=10, random_state=0).fit_predict(X)
        df[f"cluster_k{k}"] = labels.astype(str)
    return df


def add_map_offsets(df):
    # one dot per trip; a seeded random nudge keeps the dots from stacking on one origin
    rng = np.random.default_rng(0)
    df["lat_plot"] = df["lat"] + rng.uniform(-OFFSET, OFFSET, len(df))
    df["lon_plot"] = df["lon"] + rng.uniform(-OFFSET, OFFSET, len(df))
    return df


def build_cluster_summary(df):
    # one row per (k, cluster) for the cluster panel; precomputed so the page stays static
    rows = []
    for k in range(2, 9):
        for cid, sub in df.groupby(f"cluster_k{k}"):
            rows.append({
                "k": k,
                "cluster": cid,
                "trips": len(sub),
                "avg_duration": round(sub["duration_minutes"].mean(), 1),
                "avg_distance": round(sub["distance_miles"].mean(), 1),
                "sd_duration": round(sub["duration_minutes"].std(), 1),
                "low": round(sub["duration_minutes"].mean() - sub["duration_minutes"].std(), 1),
                "high": round(sub["duration_minutes"].mean() + sub["duration_minutes"].std(), 1),
                "top_mode": sub["mode_of_transportation"].mode().iat[0],
                "top_weather": sub["weather"].mode().iat[0],
            })
    return pd.DataFrame(rows)


df = add_cluster_columns(df)
df = add_map_offsets(df)
cluster_summary = build_cluster_summary(df)
def build_share_table(df, field, label):
    # one row per (k, cluster, category): the share of that cluster's trips in the category
    frames = []
    for k in range(2, 9):
        col = f"cluster_k{k}"
        counts = df.groupby([col, field]).size().rename("trips").reset_index()
        counts["share"] = counts["trips"] / counts.groupby(col)["trips"].transform("sum")
        counts = counts.rename(columns={col: "cluster", field: "category"})
        counts.insert(0, "k", k)
        frames.append(counts)
    out = pd.concat(frames, ignore_index=True)
    out["dimension"] = label
    return out

mode_shares = build_share_table(df, "mode_of_transportation", "Transport mode")
weather_shares = build_share_table(df, "weather", "Weather")
df_map = df.dropna(subset=["lat", "lon"])

# standardized color, day, weather, and modes
days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]
modes = df["mode_of_transportation"].dropna().unique().tolist()
weathers = sorted(df["weather"].dropna().unique().tolist())
palette = ["#636EFA", "#EF553B", "#00CC96", "#AB63FA", "#FFA15A",
           "#19D3F3", "#FF6692", "#B6E880", "#FF97FF", "#FECB52"]
mode_scale = alt.Scale(domain=modes, range=palette[:len(modes)])
CLUSTER_SCALE = alt.Scale(domain=[str(i) for i in range(8)], range=CLUSTER_COLORS)  # same color per id at any k

#shared state
weather_pick = alt.param(name="weather_pick", value="All")
day_pick = alt.param(name="day_pick", value="All")
k_pick = alt.param(name="k_pick", value=4,                            # K-means slider
                   bind=alt.binding_range(min=2, max=8, step=1, name="Clusters (k): "))
cluster_select = alt.selection_point(fields=["cluster"], bind="legend")   # click a cluster in the legend to isolate it; Shift+click to add more
brush = alt.selection_interval(encodings=["x"])                       # drag a distance range

WEATHER_OK = "(weather_pick == 'All' || datum.weather == weather_pick)"
DAY_OK = "(day_pick == 'All' || datum.day_of_week == day_pick)"
FILTER = f"{WEATHER_OK} && {DAY_OK}"


def with_cluster(chart):
    # "cluster" = the cluster id at the k the slider is set to
    return chart.transform_calculate(cluster="datum['cluster_k' + k_pick]")


# =====================================================================
# Cluster panel: average commute per cluster at the chosen k
# =====================================================================
def cluster_panel(summary):
    return (alt.Chart(summary).transform_filter("datum.k == k_pick")
            .mark_bar()
            .encode(x=alt.X("cluster:N", title="Cluster", sort="ascending"),
                    y=alt.Y("avg_duration:Q", title="Avg commute (Minutes)"),
                    color=alt.Color("cluster:N", legend=None, scale=CLUSTER_SCALE),
                    tooltip=[alt.Tooltip("cluster:N", title="Cluster"),
                             alt.Tooltip("trips:Q", title="Trips"),
                             alt.Tooltip("avg_duration:Q", title="Avg (min)", format=".1f"),
                             alt.Tooltip("avg_distance:Q", title="Avg distance (mi)", format=".1f"),
                             alt.Tooltip("top_mode:N", title="Most common mode"),
                             alt.Tooltip("top_weather:N", title="Most common weather")])
            .properties(title="Clusters at the chosen k: average commute per cluster",
                        width=480, height=TRIP_MAP_H))


# =====================================================================
# Basemap (same counties and highways as dashboard.py)
# =====================================================================
basemap_layers = []
with open(HIGHWAYS) as f:
    highway_features = json.load(f)["features"]
road_chart = alt.Chart(alt.Data(values=highway_features)).encode(shape="geometry:G")
minor_roads = (road_chart.transform_filter("datum.properties.kind == 'road'")
               .mark_geoshape(fill=None, stroke="#cbd5e1", strokeWidth=0.8))
interstates = (road_chart.transform_filter("datum.properties.kind == 'interstate'")
               .mark_geoshape(fill=None, stroke="#6b7280", strokeWidth=1.6))
basemap_layers = basemap_layers + [minor_roads, interstates]

if USE_BASEMAP:
    from vega_datasets import data as vdata
    counties = alt.topo_feature(vdata.us_10m.url, "counties")
    basemap = (alt.Chart(counties)
               .mark_geoshape(fill="#e5e9f0", stroke="white", strokeWidth=1.2, clip=True)
               .transform_filter(f"indexof({NEARBY_COUNTIES}, datum.id) >= 0"))
    basemap_layers = [basemap] + basemap_layers

uic = (alt.Chart(pd.DataFrame({"lat": [UIC[0]], "lon": [UIC[1]], "name": ["UIC (destination)"]}))
       .mark_point(shape="diamond", size=200, filled=True, color="#111827", stroke="white", strokeWidth=1.5)
       .encode(longitude="lon:Q", latitude="lat:Q", tooltip="name:N"))

# one dot per trip, colored by cluster; dimmed when another cluster is selected
trip_points = (with_cluster(alt.Chart(df_map).transform_filter(FILTER))
               .mark_circle(stroke="white", strokeWidth=0.8, size=110)
               .encode(longitude="lon_plot:Q", latitude="lat_plot:Q",
                       color=alt.Color("cluster:N", legend=None, scale=CLUSTER_SCALE),
                       opacity=alt.condition(cluster_select, alt.value(0.9), alt.value(0.15)),
                       tooltip=[alt.Tooltip("location_clean:N", title="Origin"),
                                alt.Tooltip("day_of_week:N", title="Day"),
                                alt.Tooltip("weather:N", title="Weather"),
                                alt.Tooltip("mode_of_transportation:N", title="Mode"),
                                alt.Tooltip("distance_miles:Q", title="Distance (mi)"),
                                alt.Tooltip("duration_minutes:Q", title="Duration (min)"),
                                alt.Tooltip("cluster:N", title="Cluster")])
               .add_params(k_pick))

trip_map = (alt.layer(*basemap_layers, trip_points, uic)
            .project(type="mercator", scale=TRIP_MAP_SCALE, center=MAP_CENTER,
                     translate=[TRIP_MAP_W / 2, TRIP_MAP_H / 2])
            .properties(title="Each dot is one trip (color = cluster at the chosen k)",
                        width=TRIP_MAP_W, height=TRIP_MAP_H))

# distance vs duration, colored by cluster; the legend isolates a cluster
scatter = (with_cluster(alt.Chart(df).transform_filter(FILTER))
           .mark_circle(size=64)
           .encode(x=alt.X("distance_miles:Q", title="Distance (Miles)",
                           axis=alt.Axis(values=list(range(0, 50, 5)))),
                   y=alt.Y("duration_minutes:Q", title="Commute Time (Minutes)"),
                   color=alt.Color("cluster:N", title="Cluster", scale=CLUSTER_SCALE),
                   opacity=alt.condition(brush & cluster_select, alt.value(0.8), alt.value(0.1)),
                   tooltip=[alt.Tooltip("day_of_week:N", title="Day"),
                            alt.Tooltip("weather:N", title="Weather"),
                            alt.Tooltip("location_clean:N", title="Origin"),
                            alt.Tooltip("mode_of_transportation:N", title="Mode"),
                            alt.Tooltip("distance_miles:Q", title="Distance (mi)"),
                            alt.Tooltip("duration_minutes:Q", title="Duration (min)"),
                            alt.Tooltip("cluster:N", title="Cluster")])
           .add_params(brush, cluster_select, weather_pick, day_pick)
           .properties(title="Drag a distance range; click a cluster in the legend to isolate it",
                       width=500, height=500))

# What each cluster is made of: each column is one cluster, and each cell is the share of that
# cluster's trips in that category. Columns add up to 100%, so read down a column.
def share_heatmap(shares, title):
    # both layers read the same precomputed rows and use identical axis encodings,
    # so the labels sit exactly on their cells
    base = alt.Chart(shares).transform_filter("datum.k == k_pick")
    heat = base.mark_rect().encode(
        x=alt.X("cluster:N", title="Cluster", sort="ascending"),
        y=alt.Y("category:N", title=None),
        color=alt.Color("share:Q", title="Share of cluster",
                        scale=alt.Scale(scheme="blues", domain=[0, 1]),
                        legend=alt.Legend(format=".0%")),
        tooltip=[alt.Tooltip("cluster:N", title="Cluster"),
                 alt.Tooltip("category:N", title=title),
                 alt.Tooltip("share:Q", title="Share of cluster", format=".0%"),
                 alt.Tooltip("trips:Q", title="Trips")])
    labels = base.mark_text(fontSize=12, color="#111827").encode(
        x=alt.X("cluster:N", title="Cluster", sort="ascending"),
        y=alt.Y("category:N", title=None),
        text=alt.Text("share:Q", format=".0%"))
    return (heat + labels).properties(
        title=f"What each cluster is made of: {title.lower()} share", width=450, height=450)

mode_heat = share_heatmap(mode_shares, "Transport mode")
weather_heat = share_heatmap(weather_shares, "Weather")

# average commute by day, one bar per cluster
bars = (with_cluster(alt.Chart(df).transform_filter(WEATHER_OK))
        .transform_filter(DAY_OK)
        .mark_bar()
        .encode(x=alt.X("day_of_week:N", sort=days_order, title="Day of Week"),
                xOffset=alt.XOffset("cluster:N"),
                y=alt.Y("mean(duration_minutes):Q", title="Average Commute (Minutes)", stack=None),
                color=alt.Color("cluster:N", legend=None, scale=CLUSTER_SCALE),
                opacity=alt.condition(cluster_select, alt.value(1), alt.value(0.2)),
                tooltip=[alt.Tooltip("day_of_week:N", title="Day"),
                         alt.Tooltip("cluster:N", title="Cluster"),
                         alt.Tooltip("mean(duration_minutes):Q", title="Avg (min)", format=".1f"),
                         alt.Tooltip("count():Q", title="Trips")])
        .properties(title="Average commute by day and cluster (Day dropdown highlights)",
                    width=500, height=500))

# average and spread per cluster at the chosen k, from the precomputed summary (same approach as the
# cluster panel, so changing k can't leave old bars behind); unselected clusters are faded, not removed
def cluster_spread(summary):
    base = alt.Chart(summary).transform_filter("datum.k == k_pick")
    bars = base.mark_bar().encode(
        y=alt.Y("cluster:N", title="Cluster"),
        x=alt.X("avg_duration:Q", title="Avg Commute Time (Minutes), error bar = ±1 SD"),
        color=alt.Color("cluster:N", legend=None, scale=CLUSTER_SCALE),
        opacity=alt.condition(cluster_select, alt.value(0.85), alt.value(0.2)),
        tooltip=[alt.Tooltip("cluster:N", title="Cluster"),
                 alt.Tooltip("avg_duration:Q", title="Mean (min)", format=".1f"),
                 alt.Tooltip("sd_duration:Q", title="SD (min)", format=".1f"),
                 alt.Tooltip("trips:Q", title="Trips")])
    spread = base.mark_rule(color="black").encode(
        y=alt.Y("cluster:N"),
        x=alt.X("low:Q"),
        x2="high:Q",
        opacity=alt.condition(cluster_select, alt.value(1), alt.value(0.2)))
    return (bars + spread).properties(
        title="Average and spread per cluster (all trips at the chosen k)", width=430, height=300)

summary = cluster_spread(cluster_summary)
# UI assembling
top = alt.hconcat(trip_map, cluster_panel(cluster_summary)).resolve_scale(color="independent")
middle = alt.hconcat(mode_heat, weather_heat).resolve_scale(color="independent")
bottom = alt.hconcat(scatter, bars).resolve_scale(color="independent")

dashboard = (
    alt.vconcat(top, middle, bottom)
    .resolve_scale(color="independent", size="independent")
    .configure(background="#ffffff")
    .configure_view(stroke=None)
    .configure_title(anchor="start", fontSize=14, color="#1f2937", offset=10)
    .configure_axis(labelColor="#4b5563", titleColor="#374151", gridColor="#eef0f4",
                    domainColor="#d1d5db", tickColor="#d1d5db")
    .configure_legend(labelColor="#4b5563", titleColor="#374151")
    .configure_concat(spacing=36)
)


def options_html(values):
    return "".join(f'<option value="{v}">{v}</option>' for v in ["All"] + values)

HTML = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>K-means clusters of campus commutes</title>
<script src="https://cdn.jsdelivr.net/npm/vega@5"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-lite@5"></script>
<script src="https://cdn.jsdelivr.net/npm/vega-embed@6"></script>
<style>
  body {{ background:#be95c4; font-family:'Segoe UI', system-ui, sans-serif; margin:0; padding:24px; }}
  .card {{ background:#fff; border-radius:14px; padding:22px 26px;
           box-shadow:0 2px 14px rgba(15,23,42,.08); width:fit-content; margin:0 auto; }}
  h1 {{ margin:0 0 4px; font-size:26px; color:#111827; }}
  .sub {{ margin:0 0 16px; font-size:13px; color:#6b7280; }}
  .tabs {{ display:flex; gap:8px; margin-bottom:14px; }}
  .tabs a {{ padding:6px 14px; border-radius:999px; font-size:13px; text-decoration:none;
             color:#374151; background:#e5e7eb; }}
  .tabs a.active {{ background:#111827; color:#fff; }}
  .filters {{ display:flex; gap:28px; align-items:center; padding:12px 16px; margin-bottom:18px;
              background:#f3f4f8; border:1px solid #e5e7eb; border-radius:10px; }}
  .filters label {{ font-weight:600; color:#374151; font-size:14px; display:flex; align-items:center; gap:8px; }}
  .filters select {{ padding:6px 12px; border:1px solid #cbd5e1; border-radius:6px;
                     background:#fff; font-size:14px; }}
</style>
</head>
<body>
<div class="card">
  <div class="tabs">
    <a href="dashboard.html">Commute modes</a>
    <a href="kmeans_dashboard.html" class="active">K-means clusters</a>
  </div>
  <h1>What shapes a commute to campus?</h1>
  <p class="sub">Every view on this page is grouped by K-means cluster. Use the slider to choose k, click a cluster in the scatter legend to isolate it, and drag a distance range on the scatter.</p>
  <div class="filters">
    <label>Weather <select id="weather">{options_html(weathers)}</select></label>
    <label>Day <select id="day">{options_html(days_order)}</select></label>
  </div>
  <div id="vis"></div>
</div>
<script>
  const spec = {dashboard.to_json()};
  vegaEmbed('#vis', spec, {{actions:false}}).then(res => {{
    const view = res.view;
    document.getElementById('weather').addEventListener('change', e => {{
      view.signal('weather_pick', e.target.value).run();
    }});
    document.getElementById('day').addEventListener('change', e => {{
      view.signal('day_pick', e.target.value).run();
    }});
  }});
</script>
</body>
</html>"""

OUT.write_text(HTML, encoding="utf-8")
print(f"Saved {OUT}")