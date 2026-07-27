import pandas as pd

input_path = "output/phase4B_momentum_results.csv"

df = pd.read_csv(input_path)

df["ImpulseDate"] = pd.to_datetime(df["ImpulseDate"])
df["Year"] = df["ImpulseDate"].dt.year

# Remove unresolved if any
df = df[df["R"].notna()].copy()

grouped = df.groupby("Year")

print("------ Phase 4B Yearly Breakdown ------")

for year, group in grouped:

    total = len(group)
    wins = (group["Outcome"] == "WIN").sum()
    losses = (group["Outcome"] == "LOSS").sum()

    win_rate = wins / total if total > 0 else 0
    avg_R = group["R"].mean()

    gross_profit = group[group["Outcome"] == "WIN"]["R"].sum()
    gross_loss = group[group["Outcome"] == "LOSS"]["R"].sum()

    if gross_loss != 0:
        profit_factor = abs(gross_profit / gross_loss)
        pf_str = f"{profit_factor:.3f}"
    else:
        pf_str = "Infinity"

    print(f"\nYear: {year}")
    print(f"Trades: {total}")
    print(f"Wins: {wins}")
    print(f"Losses: {losses}")
    print(f"Win Rate: {win_rate:.3f}")
    print(f"Average R: {avg_R:.3f}")
    print(f"Profit Factor: {pf_str}")

print("\n----------------------------------------")