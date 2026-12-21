import pandas as pd

DATA_PATH = "data/raw/security_checkpoint_data.xlsx"
EXPERIMENTAL_DAYS = ["2018_12_06", "2018_12_17", "2018_12_18"]
START_COL = "Time Start Baggage drop off"
END_COL = "Time End Baggage drop off"
MAX_SERVICE_TIME = 600  # seconds
MIN_SERVICE_TIME = 1 # seconds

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

    df = df[~is_too_long]

    is_too_short = df["service_time"] < MIN_SERVICE_TIME

    print(f"Service Times for {stage_name} < {MIN_SERVICE_TIME} seconds Removed: {is_too_short.sum()}")

    df = df[~is_too_short]

    return df


df = pd.concat(sheets, names=["day", "row"]).reset_index(level="day")
df["date"] = df["day"].str[:10]
df["experimental"] = df["date"].isin(EXPERIMENTAL_DAYS)

missing_start_row = df[START_COL].isna()
missing_end_row = df[END_COL].isna()

either_missing = missing_start_row | missing_end_row

print(df[either_missing][["day", START_COL, END_COL]])

print(len(df))

print(list(df.columns))

bag_drop = calculate_service_time(df, START_COL, END_COL, "Bag-Drop")

#print(bag_drop.sort_values("service_time", ascending=False).head(5)[["day", START_COL, END_COL, "service_time"]])

print(bag_drop.sort_values("service_time", ascending=True).head(5)[["day", START_COL, END_COL, "service_time"]])


print("Bag-Drop Service Time Statistics:", bag_drop["service_time"].describe())     
