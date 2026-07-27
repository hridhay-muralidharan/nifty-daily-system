from strategies.phase4c_momentum_2x import (
    load_daily_data,
    load_impulses,
    summarize_results,
    run_phase4c_on_period,
)

# ---------- CONFIG ----------
data_folder = "data/index"
impulse_input_path = "output/bos_impulse_events.csv"
output_path = "output/phase4C_momentum_2x_results.csv"

# ---------- LOAD INPUTS ----------
df = load_daily_data(data_folder)
impulse_df = load_impulses(impulse_input_path)
results_df = run_phase4c_on_period(df, impulse_df, df["Date"].min(), df["Date"].max())

# ---------- EXPORT ----------
results_df.to_csv(output_path, index=False)
summary = summarize_results(results_df)

print("Phase 4C Momentum 2x Target Test complete.")
print(f"Total trades: {summary['Total trades']}")
print(f"Wins: {summary['Wins']}")
print(f"Losses: {summary['Losses']}")
print(f"Win rate: {summary['Win rate']:.2f}%")
print(f"Expectancy: {summary['Expectancy']:.3f}")
if summary["Profit factor"] == float("inf"):
    print("Profit factor: inf")
else:
    print(f"Profit factor: {summary['Profit factor']:.3f}")
print(f"Results saved to {output_path}")

