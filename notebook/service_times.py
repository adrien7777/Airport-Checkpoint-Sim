import pandas as pd

DATA_PATH = "data/raw/security_checkpoint_data.xlsx"
EXPERIMENTAL_DAYS = ["2018_12_06", "2018_12_17", "2018_12_18"]
START_COL = "Time Start Baggage drop off"
END_COL = "Time End Baggage drop off"
START_RECLAIM = "Time Start Baggage reclaim"
END_RECLAIM = "Time End Baggage reclaim"
MAX_SERVICE_TIME = 600  # seconds
MIN_SERVICE_TIME = 1 # seconds
START_PATDOWN = "Time Start WTMD check"
END_PATDOWN = "Time End WTMD check"
START_ETD = "Time Start ETD check"
END_ETD = "Time End ETD check"
START_BAGCHECK = "Time Start Baggage Check"
END_BAGCHECK = "Time End Baggage Check"

sheets = pd.read_excel(DATA_PATH, sheet_name=None)
print("Sheets loaded:", len(sheets))
print("Sheets names:", list(sheets.keys()))
print()


def hhmmss_to_seconds(t):
    """Convert a time string in the format hh:mm:ss to seconds."""
    hours = t // 10000
    minutes = (t // 100) % 100
    seconds = t % 100
    return hours * 3600 + minutes * 60 + seconds

def calculate_service_time(df, start_col, end_col, stage_name):
    """Calculate service time in seconds for each passenger."""

    df = df.copy()

    df[start_col] = pd.to_numeric(df[start_col], errors='coerce')
    df[end_col] = pd.to_numeric(df[end_col], errors='coerce')

    df = df.dropna(subset=[start_col, end_col])
    df["start_s"] = hhmmss_to_seconds(df[start_col])
    df["end_s"] = hhmmss_to_seconds(df[end_col])

    print(f"{stage_name} after dropna: {len(df)}")
    
    df["service_time"] = df["end_s"] - df["start_s"]

    is_negative  = df["service_time"] < 0

    print(f"Negative Service Times for {stage_name} Removed: {is_negative.sum()}")

    df = df[~is_negative]

    is_too_long = df["service_time"] > MAX_SERVICE_TIME

    print(f"Service Times for {stage_name} > {MAX_SERVICE_TIME} seconds Removed: {is_too_long.sum()}")
    
    
    # print(df[is_too_long][["day", start_col, end_col, "service_time"]])

    df = df[~is_too_long]

    is_too_short = df["service_time"] < MIN_SERVICE_TIME

    print(f"Service Times for {stage_name} < {MIN_SERVICE_TIME} seconds Removed: {is_too_short.sum()}")

    df = df[~is_too_short]

    return df


df = pd.concat(sheets, names=["day", "row"]).reset_index(level="day")
df["date"] = df["day"].str[:10]
df["experimental"] = df["date"].isin(EXPERIMENTAL_DAYS)
print(df[START_PATDOWN].notna().sum())
print(df[END_PATDOWN].notna().sum())
print(df[START_ETD].notna().sum())
print(df[END_ETD].notna().sum())
print(df[START_BAGCHECK].notna().sum())
print(df[END_BAGCHECK].notna().sum())

patdown_df = calculate_service_time(df, START_PATDOWN, END_PATDOWN, "Pat-Down")
etd_df = calculate_service_time(df, START_ETD, END_ETD, "ETD")
bagcheck_df = calculate_service_time(df, START_BAGCHECK, END_BAGCHECK, "Bag-Check")

print(f"Pat-Down Max {patdown_df['service_time'].max()} seconds")
print(f"ETD Max {etd_df['service_time'].max()} seconds")
print(f"Bag-Check Max {bagcheck_df['service_time'].max()} seconds")

missing_start_row = df[START_COL].isna()
missing_end_row = df[END_COL].isna()

either_missing = missing_start_row | missing_end_row

print(df[either_missing][["day", START_COL, END_COL]])

print(len(df))

print(list(df.columns))

bag_drop = calculate_service_time(df, START_COL, END_COL, "Bag-Drop")

bag_reclaim = calculate_service_time(df, START_RECLAIM, END_RECLAIM, "Bag-Reclaim")

#print(bag_drop.sort_values("service_time", ascending=False).head(5)[["day", START_COL, END_COL, "service_time"]])
#print(bag_drop.sort_values("service_time", ascending=True).head(5)[["day", START_COL, END_COL, "service_time"]])
#print(df[START_RECLAIM].dtype)
#converted = pd.to_numeric(df[START_RECLAIM], errors='coerce')
#is_text = converted.isna() & df[START_RECLAIM].notna()

#print(df[is_text][["day", START_RECLAIM, END_RECLAIM]])

print(patdown_df["service_time"].describe())
print(etd_df["service_time"].describe())
print(bagcheck_df["service_time"].describe())


print(f" Pat-Down Stats {patdown_df.groupby('experimental')['service_time'].agg(['mean', 'median', 'min', 'max', 'count'])}")
print(f" ETD Stats {etd_df.groupby('experimental')['service_time'].agg(['mean', 'median', 'min', 'max', 'count'])}")
print(f" Bag-Check Stats {bagcheck_df.groupby('experimental')['service_time'].agg(['mean', 'median', 'min', 'max', 'count'])}")
print(f" Bag-Drop Stats {bag_drop.groupby('experimental')['service_time'].agg(['mean', 'median', 'min', 'max', 'count'])}")
print(f" Bag-Reclaim Stats {bag_reclaim.groupby('experimental')['service_time'].agg(['mean', 'median', 'min', 'max', 'count'])}")

print("Bag-Reclaim Service Time Statistics:", bag_reclaim["service_time"].describe())   

print("Bag-Drop Service Time Statistics:", bag_drop["service_time"].describe())     


# ------------------ Block 2: Server Capacity from Overlaps -------------------------------

bag_drop_results = {}

for d in bag_drop["day"].unique():
    
    bag_drop_day = bag_drop[bag_drop["day"] == d]

    start = pd.DataFrame({"time": bag_drop_day["start_s"], "change": 1})
    end = pd.DataFrame({"time": bag_drop_day["end_s"], "change": -1})

    events = pd.concat([start, end])

    events = events.sort_values(["time", "change"])

    events["busy"] = events["change"].cumsum()

    bag_drop_results[d] = events["busy"].max()

print("Max Bag-Drop Busy Servers by Day:", bag_drop_results)


d = "2018_03_12"

bag_drop_day = bag_drop[bag_drop["day"] == d]

start = pd.DataFrame({"time": bag_drop_day["start_s"], "change": 1})
end = pd.DataFrame({"time": bag_drop_day["end_s"], "change": -1})

events = pd.concat([start, end])

events = events.sort_values(["time", "change"])

events["busy"] = events["change"].cumsum()

events["duration"] = events["time"].shift(-1) - events["time"]

time_at_next_level = events.groupby("busy")["duration"].sum()

print(time_at_next_level)

bag_reclaim_results = {}

for d in bag_reclaim["day"].unique():
    
    bag_reclaim_day = bag_reclaim[bag_reclaim["day"] == d]

    start = pd.DataFrame({"time": bag_reclaim_day["start_s"], "change": 1})
    end = pd.DataFrame({"time": bag_reclaim_day["end_s"], "change": -1})

    events = pd.concat([start, end])

    events = events.sort_values(["time", "change"])

    events["busy"] = events["change"].cumsum()

    bag_reclaim_results[d] = events["busy"].max()

print("Max Bag-Reclaim Busy Servers by Day:", bag_reclaim_results)



d = "2018_03_31"

bag_reclaim_day = bag_reclaim[bag_reclaim["day"] == d]

start = pd.DataFrame({"time": bag_reclaim_day["start_s"], "change": 1})
end = pd.DataFrame({"time": bag_reclaim_day["end_s"], "change": -1})

events = pd.concat([start, end])

events = events.sort_values(["time", "change"])

events["busy"] = events["change"].cumsum()

events["duration"] = events["time"].shift(-1) - events["time"]

time_at_next_level = events.groupby("busy")["duration"].sum()

print(time_at_next_level)

# --------------- Block: Arrivals per Hour ---------------------

bag_drop["hour"] = bag_drop["start_s"] // 3600
print(bag_drop[["day", "start_s", "hour"]].head(10))
print(sorted(bag_drop["hour"].unique()))

counts = bag_drop.groupby(["day", "hour"]).size()
print(counts)

arrival_windows = bag_drop.groupby("day")["start_s"].agg(["min", "max"])
print(arrival_windows)

rows = []

for (day, hour ), counts in counts.items():

    start = arrival_windows.loc[day, "min"]
    end = arrival_windows.loc[day, "max"]
    hour_start = hour * 3600
    hour_end = (hour + 1) * 3600

    observed = min(end, hour_end) - max(start, hour_start)
    observed = max(observed, 0)

    rows.append({"Day": day, "Hour": hour, "Count": counts, "Observed": observed})

hourly = pd.DataFrame(rows)
print(hourly)

by_hour = hourly.groupby("Hour")[["Count", "Observed"]].sum()

by_hour["rate_per_hour"] = by_hour["Count"] / (by_hour["Observed"] / 3600)

print(by_hour)