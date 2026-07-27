import pandas as pd
import os

# ---------- CONFIG ----------
data_folder = "data/index"
impulse_input_path = "output/bos_impulse_events.csv"
output_path = "output/phase4B_momentum_results.csv"

# ---------- LOAD DAILY DATA ----------
all_files = [f for f in os.listdir(data_folder) if f.endswith(".csv")]

df_list = []
for file in all_files:
    file_path = os.path.join(data_folder, file)
    temp_df = pd.read_csv(file_path)
    df_list.append(temp_df)

df = pd.concat(df_list, ignore_index=True)

df.columns = df.columns.str.strip()
df = df[['Date', 'Open', 'High', 'Low', 'Close']]
df['Date'] = pd.to_datetime(df['Date'], format='%d-%b-%Y')
df = df.sort_values('Date').reset_index(drop=True)

# ---------- LOAD IMPULSE EVENTS ----------
impulse_df = pd.read_csv(impulse_input_path)
impulse_df['Date'] = pd.to_datetime(impulse_df['Date'])
impulse_df = impulse_df[impulse_df['ImpulseQualified'] == True].reset_index(drop=True)

results = []

# ---------- MOMENTUM TEST ----------
for i in range(len(impulse_df)):

    impulse_date = impulse_df.loc[i, 'Date']
    impulse_index = df.index[df['Date'] == impulse_date][0]

    if impulse_index + 1 >= len(df):
        continue

    impulse_high = df.loc[impulse_index, 'High']
    impulse_low = df.loc[impulse_index, 'Low']
    impulse_close = df.loc[impulse_index, 'Close']

    impulse_range = impulse_high - impulse_low

    if impulse_range == 0:
        continue

    entry_price = impulse_close
    stop_price = impulse_low
    target_price = impulse_high + impulse_range

    outcome = "UNRESOLVED"
    R = None

    for j in range(impulse_index + 1, len(df)):

        high_j = df.loc[j, 'High']
        low_j = df.loc[j, 'Low']

        # Stop first (conservative)
        if low_j <= stop_price:
            outcome = "LOSS"
            R = -1
            break

        if high_j >= target_price:
            outcome = "WIN"
            R = (target_price - entry_price) / (entry_price - stop_price)
            break

    results.append({
        "ImpulseDate": impulse_date,
        "EntryPrice": entry_price,
        "StopPrice": stop_price,
        "TargetPrice": target_price,
        "Outcome": outcome,
        "R": R
    })

# ---------- EXPORT ----------
results_df = pd.DataFrame(results)
results_df.to_csv(output_path, index=False)

print("Phase 4B Momentum Test complete.")
print(f"Total Trades: {len(results_df)}")
print(f"Wins: {(results_df['Outcome'] == 'WIN').sum()}")
print(f"Losses: {(results_df['Outcome'] == 'LOSS').sum()}")
print(f"Unresolved: {(results_df['Outcome'] == 'UNRESOLVED').sum()}")

if len(results_df) > 0:
    expectancy = results_df['R'].dropna().mean()
    print(f"Average R (Expectancy): {expectancy:.3f}")

print(f"Results saved to {output_path}")
