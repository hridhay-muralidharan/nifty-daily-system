from __future__ import annotations

import os
from typing import Dict

import pandas as pd

DATE_FORMAT = "%d-%b-%Y"
OHLC_COLUMNS = ["Date", "Open", "High", "Low", "Close"]


def load_daily_data(folder_path: str) -> pd.DataFrame:
    all_files = sorted(f for f in os.listdir(folder_path) if f.endswith(".csv"))
    if not all_files:
        raise FileNotFoundError(f"No CSV files found in {folder_path}")

    df_list = []
    for file in all_files:
        file_path = os.path.join(folder_path, file)
        temp_df = pd.read_csv(file_path)
        df_list.append(temp_df)

    df = pd.concat(df_list, ignore_index=True)
    df.columns = df.columns.str.strip()
    df = df[OHLC_COLUMNS]
    df["Date"] = pd.to_datetime(df["Date"], format=DATE_FORMAT)
    df = df.sort_values("Date").reset_index(drop=True)
    return df


def load_impulses(path: str) -> pd.DataFrame:
    impulse_df = pd.read_csv(path)
    impulse_df["Date"] = pd.to_datetime(impulse_df["Date"])
    impulse_df = impulse_df[impulse_df["ImpulseQualified"] == True].reset_index(drop=True)
    return impulse_df


def run_phase4c_on_period(
    full_df: pd.DataFrame,
    full_impulses: pd.DataFrame,
    start_date: pd.Timestamp,
    end_date: pd.Timestamp,
) -> pd.DataFrame:
    period_df = full_df[(full_df["Date"] >= start_date) & (full_df["Date"] <= end_date)].copy()
    period_df = period_df.reset_index(drop=True)

    period_impulses = full_impulses[
        (full_impulses["Date"] >= start_date) & (full_impulses["Date"] <= end_date)
    ].copy()
    period_impulses = period_impulses.reset_index(drop=True)

    results = []

    for i in range(len(period_impulses)):
        impulse_date = period_impulses.loc[i, "Date"]

        matching_idx = period_df.index[period_df["Date"] == impulse_date]
        if len(matching_idx) == 0:
            continue

        impulse_index = matching_idx[0]
        if impulse_index + 1 >= len(period_df):
            continue

        impulse_high = period_df.loc[impulse_index, "High"]
        impulse_low = period_df.loc[impulse_index, "Low"]
        impulse_close = period_df.loc[impulse_index, "Close"]
        impulse_range = impulse_high - impulse_low

        if impulse_range == 0:
            continue

        entry_price = impulse_close
        stop_price = impulse_low
        target_price = impulse_high + (2 * impulse_range)

        outcome = "UNRESOLVED"
        r_multiple = None

        for j in range(impulse_index + 1, len(period_df)):
            high_j = period_df.loc[j, "High"]
            low_j = period_df.loc[j, "Low"]

            # Frozen execution ordering: stop check first, then target.
            if low_j <= stop_price:
                outcome = "LOSS"
                r_multiple = -1
                break

            if high_j >= target_price:
                outcome = "WIN"
                r_multiple = (target_price - entry_price) / (entry_price - stop_price)
                break

        results.append(
            {
                "ImpulseDate": impulse_date,
                "EntryPrice": entry_price,
                "StopPrice": stop_price,
                "TargetPrice": target_price,
                "Outcome": outcome,
                "R": r_multiple,
            }
        )

    return pd.DataFrame(results)


def summarize_results(results_df: pd.DataFrame) -> Dict[str, float]:
    total_trades = len(results_df)
    wins = (results_df["Outcome"] == "WIN").sum() if total_trades > 0 else 0
    losses = (results_df["Outcome"] == "LOSS").sum() if total_trades > 0 else 0

    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0.0
    expectancy = results_df["R"].dropna().mean() if total_trades > 0 else 0.0

    positive_r_sum = results_df.loc[results_df["R"] > 0, "R"].sum() if total_trades > 0 else 0.0
    negative_r_sum = results_df.loc[results_df["R"] < 0, "R"].sum() if total_trades > 0 else 0.0
    profit_factor = (
        positive_r_sum / abs(negative_r_sum) if negative_r_sum != 0 else float("inf")
    )
    total_r = results_df["R"].dropna().sum() if total_trades > 0 else 0.0

    return {
        "Total trades": int(total_trades),
        "Wins": int(wins),
        "Losses": int(losses),
        "Win rate": win_rate,
        "Expectancy": expectancy,
        "Profit factor": profit_factor,
        "Total R accumulated": total_r,
    }


def print_summary(title: str, summary: Dict[str, float]) -> None:
    print(title)
    print(f"Total trades: {summary['Total trades']}")
    print(f"Wins: {summary['Wins']}")
    print(f"Losses: {summary['Losses']}")
    print(f"Win rate: {summary['Win rate']:.2f}%")
    print(f"Expectancy: {summary['Expectancy']:.3f}")
    if summary["Profit factor"] == float("inf"):
        print("Profit factor: inf")
    else:
        print(f"Profit factor: {summary['Profit factor']:.3f}")
    print(f"Total R accumulated: {summary['Total R accumulated']:.3f}")

