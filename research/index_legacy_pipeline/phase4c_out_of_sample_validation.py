import pandas as pd
from strategies.phase4c_momentum_2x import (
    load_daily_data,
    load_impulses,
    print_summary,
    run_phase4c_on_period,
    summarize_results,
)

# ---------- CONFIG ----------
data_folder = "data/index"
impulse_input_path = "output/bos_impulse_events.csv"

IS_START = pd.Timestamp("2012-01-01")
IS_END = pd.Timestamp("2019-12-31")
OOS_START = pd.Timestamp("2020-01-01")
OOS_END = pd.Timestamp("2025-12-31")


if __name__ == "__main__":
    daily_df = load_daily_data(data_folder)
    impulses_df = load_impulses(impulse_input_path)

    is_results = run_phase4c_on_period(daily_df, impulses_df, IS_START, IS_END)
    oos_results = run_phase4c_on_period(daily_df, impulses_df, OOS_START, OOS_END)

    is_summary = summarize_results(is_results)
    oos_summary = summarize_results(oos_results)

    print_summary("=== IN-SAMPLE RESULTS (2012-2019) ===", is_summary)
    print()
    print_summary("=== OUT-OF-SAMPLE RESULTS (2020-2025) ===", oos_summary)


