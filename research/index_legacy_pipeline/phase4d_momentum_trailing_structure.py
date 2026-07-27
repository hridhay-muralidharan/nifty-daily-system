import os
import pandas as pd

# ---------- CONFIG ----------
data_folder = "data/index"
impulse_input_path = "output/bos_impulse_events.csv"
output_path = "output/phase4D_momentum_trailing_results.csv"

# ---------- LOAD DAILY DATA ----------
all_files = [f for f in os.listdir(data_folder) if f.endswith(".csv")]

df_list = []
for file in all_files:
    file_path = os.path.join(data_folder, file)
    temp_df = pd.read_csv(file_path)
    df_list.append(temp_df)

df = pd.concat(df_list, ignore_index=True)

df.columns = df.columns.str.strip()
df = df[["Date", "Open", "High", "Low", "Close"]]
df["Date"] = pd.to_datetime(df["Date"], format="%d-%b-%Y")
df = df.sort_values("Date").reset_index(drop=True)

# ---------- LOAD IMPULSE EVENTS ----------
impulse_df = pd.read_csv(impulse_input_path)
impulse_df["Date"] = pd.to_datetime(impulse_df["Date"])
impulse_df = impulse_df[impulse_df["ImpulseQualified"] == True].reset_index(drop=True)

results = []

# ---------- PHASE 4D: MOMENTUM TRAILING STRUCTURE ----------
for i in range(len(impulse_df)):
    impulse_date = impulse_df.loc[i, "Date"]

    matching_indices = df.index[df["Date"] == impulse_date]
    if len(matching_indices) == 0:
        continue

    impulse_index = matching_indices[0]

    if impulse_index + 1 >= len(df):
        continue

    impulse_high = df.loc[impulse_index, "High"]
    impulse_low = df.loc[impulse_index, "Low"]
    impulse_close = df.loc[impulse_index, "Close"]

    impulse_range = impulse_high - impulse_low
    if impulse_range == 0:
        continue

    entry_price = impulse_close
    initial_stop = impulse_low
    current_stop = initial_stop

    stage1_trigger = impulse_high + (1.0 * impulse_range)
    stage2_trigger = impulse_high + (1.5 * impulse_range)
    final_target = impulse_high + (2.0 * impulse_range)

    stage1_stop = impulse_high - (0.5 * impulse_range)
    stage2_stop = impulse_high

    stage1_reached = False
    stage2_reached = False

    outcome = "UNRESOLVED"
    exit_price = None
    exit_date = None
    r_value = None

    for j in range(impulse_index + 1, len(df)):
        high_j = df.loc[j, "High"]
        low_j = df.loc[j, "Low"]
        date_j = df.loc[j, "Date"]

        # 1) Stop check first using current stop
        if low_j <= current_stop:
            outcome = "LOSS"
            exit_price = current_stop
            exit_date = date_j
            r_value = (exit_price - entry_price) / (entry_price - initial_stop)
            break

        # 2) Stage 1 trigger
        if (not stage1_reached) and (high_j >= stage1_trigger):
            stage1_reached = True
            current_stop = max(current_stop, stage1_stop)

        # 3) Stage 2 trigger
        if (not stage2_reached) and (high_j >= stage2_trigger):
            stage2_reached = True
            current_stop = max(current_stop, stage2_stop)

        # 4) Final 2x target
        if high_j >= final_target:
            outcome = "WIN"
            exit_price = final_target
            exit_date = date_j
            r_value = (exit_price - entry_price) / (entry_price - initial_stop)
            break

    results.append(
        {
            "ImpulseDate": impulse_date,
            "EntryPrice": entry_price,
            "InitialStop": initial_stop,
            "ImpulseHigh": impulse_high,
            "ImpulseLow": impulse_low,
            "ImpulseRange": impulse_range,
            "Stage1Trigger": stage1_trigger,
            "Stage2Trigger": stage2_trigger,
            "FinalTarget": final_target,
            "Stage1Reached": stage1_reached,
            "Stage2Reached": stage2_reached,
            "FinalStop": current_stop,
            "ExitDate": exit_date,
            "ExitPrice": exit_price,
            "Outcome": outcome,
            "R": r_value,
        }
    )

# ---------- EXPORT ----------
results_df = pd.DataFrame(results)
results_df.to_csv(output_path, index=False)

total_trades = len(results_df)
wins = (results_df["Outcome"] == "WIN").sum()
losses = (results_df["Outcome"] == "LOSS").sum()
win_rate = (wins / total_trades * 100.0) if total_trades > 0 else 0.0
expectancy = results_df["R"].dropna().mean() if total_trades > 0 else 0.0

positive_r_sum = results_df.loc[results_df["R"] > 0, "R"].sum()
negative_r_sum = results_df.loc[results_df["R"] < 0, "R"].sum()
profit_factor = (positive_r_sum / abs(negative_r_sum)) if negative_r_sum != 0 else float("inf")

print("Phase 4D Momentum Trailing Structure complete.")
print(f"Total trades: {total_trades}")
print(f"Wins: {wins}")
print(f"Losses: {losses}")
print(f"Win rate: {win_rate:.2f}%")
print(f"Expectancy: {expectancy:.3f}")
print(f"Profit factor: {profit_factor:.3f}" if profit_factor != float("inf") else "Profit factor: inf")
print(f"Results saved to {output_path}")

