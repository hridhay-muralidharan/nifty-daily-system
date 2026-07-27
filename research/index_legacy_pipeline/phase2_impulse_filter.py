import pandas as pd
import os

# ---------- CONFIG ----------
data_folder = "data/index"
bos_input_path = "output/bos_events.csv"
output_path = "output/bos_impulse_events.csv"

# ---------- STEP 1: LOAD FULL DAILY DATA ----------
all_files = [f for f in os.listdir(data_folder) if f.endswith(".csv")]

df_list = []

for file in all_files:
    file_path = os.path.join(data_folder, file)
    temp_df = pd.read_csv(file_path)
    df_list.append(temp_df)

df = pd.concat(df_list, ignore_index=True)

# Clean columns
df.columns = df.columns.str.strip()

# Keep required columns
df = df[['Date', 'Open', 'High', 'Low', 'Close']]

# Convert date
df['Date'] = pd.to_datetime(df['Date'], format='%d-%b-%Y')

# Sort chronologically
df = df.sort_values('Date').reset_index(drop=True)

# ---------- STEP 2: LOAD BOS EVENTS ----------
bos_df = pd.read_csv(bos_input_path)
bos_df['Date'] = pd.to_datetime(bos_df['Date'])

# ---------- STEP 3: PREPARE IMPULSE METRICS ----------
df['Body'] = (df['Close'] - df['Open']).abs()
df['AvgBody10'] = df['Body'].rolling(window=10).mean()
df['Range'] = df['High'] - df['Low']

# Prevent division by zero
df['CloseLocation'] = 0.0
valid_range = df['Range'] != 0
df.loc[valid_range, 'CloseLocation'] = (
    (df.loc[valid_range, 'Close'] - df.loc[valid_range, 'Low']) /
    df.loc[valid_range, 'Range']
)

# ---------- STEP 4: MERGE BOS WITH PRICE DATA ----------
merged = pd.merge(
    bos_df,
    df[['Date', 'Body', 'AvgBody10', 'CloseLocation']],
    on='Date',
    how='left'
)

# ---------- STEP 5: APPLY IMPULSE RULES ----------
merged['ImpulseQualified'] = False

for i in range(len(merged)):

    body = merged.loc[i, 'Body']
    avg_body = merged.loc[i, 'AvgBody10']
    close_location = merged.loc[i, 'CloseLocation']

    if pd.isna(avg_body):
        continue

    if (
        body >= 1.5 * avg_body and
        close_location >= 0.75
    ):
        merged.loc[i, 'ImpulseQualified'] = True

# ---------- STEP 6: EXPORT ----------
merged.to_csv(output_path, index=False)

print("Phase 2 complete.")
print(f"Total BOS events: {len(merged)}")
print(f"Impulse Qualified events: {merged['ImpulseQualified'].sum()}")
print(f"Results saved to {output_path}")
