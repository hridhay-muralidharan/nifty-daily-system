import pandas as pd
import os

# ---------- CONFIG ----------
impulse_input = "output/bos_impulse_events.csv"
retest_input = "output/bos_retest_analysis.csv"
momentum_input = "output/phase4B_momentum_results.csv"
output_path = "output/phase_pipeline_visual_2022_onward.csv"

START_DATE = pd.Timestamp("2022-01-01")

# ---------- LOAD FILES ----------
impulse_df = pd.read_csv(impulse_input)
retest_df = pd.read_csv(retest_input)
momentum_df = pd.read_csv(momentum_input)

# Convert dates
impulse_df["Date"] = pd.to_datetime(impulse_df["Date"])
retest_df["Date"] = pd.to_datetime(retest_df["Date"])
momentum_df["ImpulseDate"] = pd.to_datetime(momentum_df["ImpulseDate"])

# ---------- FILTER IMPULSES FROM 2022 ONWARD ----------
impulse_df = impulse_df[
    (impulse_df["ImpulseQualified"] == True) &
    (impulse_df["Date"] >= START_DATE)
].copy()

# ---------- MERGE PHASE 3 DATA ----------
pipeline_df = impulse_df.merge(
    retest_df,
    left_on="Date",
    right_on="Date",
    how="left"
)

# ---------- MERGE PHASE 4B DATA ----------
pipeline_df = pipeline_df.merge(
    momentum_df,
    left_on="Date",
    right_on="ImpulseDate",
    how="left"
)

# ---------- ADD ENTRY & EXIT DATES ----------
# Reconstruct exit date from outcome logic
# We will recompute exit date deterministically from price series

# Load daily price data for exit-date reconstruction
data_folder = "data/index"
all_files = [f for f in os.listdir(data_folder) if f.endswith(".csv")]

df_list = []
for file in all_files:
    temp = pd.read_csv(os.path.join(data_folder, file))
    df_list.append(temp)

price_df = pd.concat(df_list, ignore_index=True)
price_df.columns = price_df.columns.str.strip()
price_df = price_df[['Date', 'High', 'Low']]
price_df['Date'] = pd.to_datetime(price_df['Date'], format='%d-%b-%Y')
price_df = price_df.sort_values("Date").reset_index(drop=True)

exit_dates = []

for idx, row in pipeline_df.iterrows():

    impulse_date = row["Date"]
    entry_price = row["EntryPrice"]
    stop_price = row["StopPrice"]
    target_price = row["TargetPrice"]
    outcome = row["Outcome"]

    if pd.isna(entry_price):
        exit_dates.append(None)
        continue

    start_idx = price_df.index[price_df["Date"] == impulse_date][0]

    exit_date = None

    for i in range(start_idx + 1, len(price_df)):

        high_i = price_df.loc[i, "High"]
        low_i = price_df.loc[i, "Low"]

        if low_i <= stop_price:
            exit_date = price_df.loc[i, "Date"]
            break

        if high_i >= target_price:
            exit_date = price_df.loc[i, "Date"]
            break

    exit_dates.append(exit_date)

pipeline_df["EntryDate"] = pipeline_df["Date"]
pipeline_df["ExitDate"] = exit_dates

# ---------- CLEAN & ORDER COLUMNS ----------
final_columns = [
    "Date",
    "Body",
    "AvgBody10",
    "CloseLocation",
    "ImpulseQualified",

    "ImpulseHigh",
    "ImpulseLow",
    "ImpulseRange",
    "ContinuationOccurred",
    "StructuralFailure",
    "RetraceDepth",
    "LowestLowBeforeTermination",

    "EntryDate",
    "EntryPrice",
    "StopPrice",
    "TargetPrice",
    "ExitDate",
    "Outcome",
    "R"
]

pipeline_df = pipeline_df[final_columns]

# ---------- EXPORT ----------
pipeline_df.to_csv(output_path, index=False)

print("Phase visualization file generated.")
print(f"Rows exported: {len(pipeline_df)}")
print(f"Saved to: {output_path}")
