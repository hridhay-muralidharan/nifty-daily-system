import pandas as pd
import os

# ---------- CONFIG ----------
data_folder = "data/index"
impulse_input_path = "output/bos_impulse_events.csv"
output_path = "output/bos_retest_analysis.csv"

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

# ---------- STEP 2: LOAD IMPULSE EVENTS ----------
impulse_df = pd.read_csv(impulse_input_path)
impulse_df['Date'] = pd.to_datetime(impulse_df['Date'])

# Keep only qualified impulses
impulse_df = impulse_df[impulse_df['ImpulseQualified'] == True].reset_index(drop=True)

results = []

# ---------- STEP 3: STRUCTURAL RETEST TRACKING ----------
for i in range(len(impulse_df)):

    impulse_date = impulse_df.loc[i, 'Date']

    # Locate impulse candle index
    impulse_index = df.index[df['Date'] == impulse_date][0]

    # Ensure there is at least one forward candle
    if impulse_index + 1 >= len(df):
        continue

    impulse_high = df.loc[impulse_index, 'High']
    impulse_low = df.loc[impulse_index, 'Low']
    impulse_range = impulse_high - impulse_low

    if impulse_range == 0:
        continue

    # âœ… Correct baseline: start from first forward candle
    lowest_low_after = df.loc[impulse_index + 1, 'Low']

    structural_failure = False
    continuation = False

    # Track forward candles
    for j in range(impulse_index + 1, len(df)):

        current_low = df.loc[j, 'Low']
        current_high = df.loc[j, 'High']

        # Update lowest pullback low
        lowest_low_after = min(lowest_low_after, current_low)

        retrace_depth = (impulse_high - lowest_low_after) / impulse_range

        # Structural failure (Low-based excursion)
        if retrace_depth > 0.70:
            structural_failure = True
            break

        # Structural continuation (High-based excursion)
        if current_high > impulse_high:
            continuation = True
            break

    retrace_depth = (impulse_high - lowest_low_after) / impulse_range
    in_ideal_zone = 0.30 <= retrace_depth <= 0.60

    results.append({
        "Date": impulse_date,
        "ImpulseHigh": impulse_high,
        "ImpulseLow": impulse_low,
        "ImpulseRange": impulse_range,
        "LowestLowBeforeTermination": lowest_low_after,
        "RetraceDepth": retrace_depth,
        "ContinuationOccurred": continuation,
        "StructuralFailure": structural_failure,
        "InIdealZone": in_ideal_zone
    })

# ---------- STEP 4: EXPORT ----------
results_df = pd.DataFrame(results)
results_df.to_csv(output_path, index=False)

print("Phase 3 v3 (Corrected Structural Termination) complete.")
print(f"Total Impulses Processed: {len(results_df)}")
print(f"Continuations: {results_df['ContinuationOccurred'].sum()}")
print(f"Structural Failures: {results_df['StructuralFailure'].sum()}")
print(f"Ideal Zone Retests: {results_df['InIdealZone'].sum()}")
print(f"Results saved to {output_path}")
