import pandas as pd

DATA_PATH = "data/raw/security_checkpoint_data.xlsx"
EXPERIMENTAL_DAYS = ["2018_12_06", "2018_12_17", "2018_12_18"]
START_COL = "Time Start Baggage drop off"
END_COL = "Time End Baggage drop off"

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
    
    df["service_time"] = df["end_s"] - df["start_s"]

    is_negative  = df["service_time"] < 0

    print(f"Negative Service Times for {stage_name} Removed: {is_negative.sum()}")

    df = df[~is_negative]

    return df

df = pd.concat(sheets, names=["day", "row"]).reset_index(level="day")
df["date"] = df["day"].str[:10]
df["experimental"] = df["date"].isin(EXPERIMENTAL_DAYS)

print(len(df))

print(list(df.columns))

bag_drop = calculate_service_time(df, START_COL, END_COL, "Bag-Drop")

print("Bag-Drop Service Time Statistics:", bag_drop["service_time"].describe())     
