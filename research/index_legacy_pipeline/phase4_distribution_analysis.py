import pandas as pd

input_path = "output/phase4B_momentum_results.csv"

df = pd.read_csv(input_path)

# Remove unresolved if any
df = df[df["R"].notna()].copy()

total_trades = len(df)
wins = df[df["Outcome"] == "WIN"]
losses = df[df["Outcome"] == "LOSS"]

win_rate = len(wins) / total_trades if total_trades > 0 else 0

avg_R = df["R"].mean()
median_R = df["R"].median()
std_R = df["R"].std()

avg_win = wins["R"].mean() if len(wins) > 0 else 0
avg_loss = losses["R"].mean() if len(losses) > 0 else 0

max_R = df["R"].max()
min_R = df["R"].min()

gross_profit = wins["R"].sum()
gross_loss = losses["R"].sum()

profit_factor = abs(gross_profit / gross_loss) if gross_loss != 0 else None

print("------ Phase 4 Distribution Analysis ------")
print(f"Total Trades: {total_trades}")
print(f"Win Rate: {win_rate:.3f}")
print(f"Average R: {avg_R:.3f}")
print(f"Median R: {median_R:.3f}")
print(f"Std Dev R: {std_R:.3f}")
print("")
print(f"Average Win R: {avg_win:.3f}")
print(f"Average Loss R: {avg_loss:.3f}")
print(f"Max R: {max_R:.3f}")
print(f"Min R: {min_R:.3f}")
print("")
print(f"Profit Factor: {profit_factor:.3f}")
print("--------------------------------------------")