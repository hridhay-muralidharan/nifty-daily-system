import pandas as pd
import os

# ---------- STEP 1: LOAD ALL CSV FILES ----------
data_folder = "data/index"

all_files = [f for f in os.listdir(data_folder) if f.endswith(".csv")]

df_list = []

for file in all_files:
    file_path = os.path.join(data_folder, file)
    temp_df = pd.read_csv(file_path)
    df_list.append(temp_df)

df = pd.concat(df_list, ignore_index=True)

# ---------- STEP 2: CLEAN & STANDARDIZE ----------
# Remove extra spaces from column names
df.columns = df.columns.str.strip()

# Keep only required columns
df = df[['Date', 'Open', 'High', 'Low', 'Close']]

# Convert Date column properly (NSE format: 31-DEC-2012)
df['Date'] = pd.to_datetime(df['Date'], format='%d-%b-%Y')

# Sort chronologically
df = df.sort_values('Date').reset_index(drop=True)

# ---------- STEP 3: DETECT FRACTAL HIGHS ----------
df['fractal_high'] = False

for i in range(2, len(df)-2):
    if (
        df.loc[i, 'High'] > df.loc[i-1, 'High'] and
        df.loc[i, 'High'] > df.loc[i-2, 'High'] and
        df.loc[i, 'High'] > df.loc[i+1, 'High'] and
        df.loc[i, 'High'] > df.loc[i+2, 'High']
    ):
        df.loc[i, 'fractal_high'] = True

# ---------- STEP 4: DETECT BOS ----------
df['BOS'] = False

last_fractal_high = None

for i in range(len(df)):
    if df.loc[i, 'fractal_high']:
        last_fractal_high = df.loc[i, 'High']
    
    if last_fractal_high is not None:
        if df.loc[i, 'Close'] > last_fractal_high:
            df.loc[i, 'BOS'] = True
            last_fractal_high = None  # reset after break

# ---------- STEP 5: EXPORT BOS EVENTS ----------
bos_events = df[df['BOS'] == True][['Date', 'Close']]

output_path = "output/bos_events.csv"
bos_events.to_csv(output_path, index=False)

print("BOS detection complete.")
print(f"Total BOS events found: {len(bos_events)}")
print(f"Results saved to {output_path}")
