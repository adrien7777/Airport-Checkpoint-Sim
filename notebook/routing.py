import pandas as pd

DATA_PATH = "data/raw/security_checkpoint_data.xlsx"
EXPERIMENTAL_DAYS = ["2018_12_06", "2018_12_17", "2018_12_18"]
START_COL = "Time Start Baggage drop off"
END_COL = "Time End Baggage drop off"
START_RECLAIM = "Time Start Baggage reclaim"
END_RECLAIM = "Time End Baggage reclaim"
MAX_SERVICE_TIME = 600  # seconds
MIN_SERVICE_TIME = 1 # seconds

sheets = pd.read_excel(DATA_PATH, sheet_name=None)
print("Sheets loaded:", len(sheets))
print("Sheets names:", list(sheets.keys()))
print()

df = pd.concat(sheets, names=["day", "row"]).reset_index(level="day")
df["date"] = df["day"].str[:10]
df["experimental"] = df["date"].isin(EXPERIMENTAL_DAYS)

STAGE_COLUMNS = ["Time Start WTMD", "Time Start WTMD 2", "Time Start WTMD 3", "Time Start WTMD check",
                 "Time Start ETD check", "Time Start Baggage Check"]

for col in STAGE_COLUMNS:
    did_stage = df[col].notna()
    print(f"{col}: {did_stage.mean():.1%}")
    print(did_stage.groupby(df['experimental']).mean())



