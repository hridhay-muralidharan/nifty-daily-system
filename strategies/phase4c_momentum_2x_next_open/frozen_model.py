from __future__ import annotations

from typing import Dict

import pandas as pd


def run_phase4c_next_open_on_period(
    full_df: pd.DataFrame,
    full_impulses: pd.DataFrame,
    start_date: pd.Timestamp,
    end_date: pd.Timestamp,
    entry_band_r: float,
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

        impulse_index = int(matching_idx[0])
        if impulse_index + 1 >= len(period_df):
            continue

        impulse_high = float(period_df.loc[impulse_index, "High"])
        impulse_low = float(period_df.loc[impulse_index, "Low"])
        impulse_close = float(period_df.loc[impulse_index, "Close"])
        impulse_range = impulse_high - impulse_low
        if impulse_range == 0:
            continue

        stop_price = impulse_low
        target_price = impulse_high + (2 * impulse_range)
        next_open = float(period_df.loc[impulse_index + 1, "Open"])
        risk_per_share = impulse_close - stop_price
        if risk_per_share <= 0:
            continue

        lower_band = impulse_close - (entry_band_r * risk_per_share)
        upper_band = impulse_close + (entry_band_r * risk_per_share)

        skip_reason = ""
        entry_price = None
        if next_open <= stop_price:
            skip_reason = "SKIP_GAP_BELOW_STOP"
        elif next_open >= target_price:
            skip_reason = "SKIP_GAP_ABOVE_TARGET"
        elif next_open < lower_band or next_open > upper_band:
            skip_reason = "SKIP_OUTSIDE_ENTRY_BAND"
        else:
            entry_price = next_open

        if entry_price is None:
            results.append(
                {
                    "ImpulseDate": impulse_date,
                    "EntryPrice": None,
                    "StopPrice": stop_price,
                    "TargetPrice": target_price,
                    "Outcome": "SKIPPED",
                    "SkipReason": skip_reason,
                    "R": None,
                }
            )
            continue

        outcome = "UNRESOLVED"
        r_multiple = None

        for j in range(impulse_index + 1, len(period_df)):
            high_j = float(period_df.loc[j, "High"])
            low_j = float(period_df.loc[j, "Low"])

            # Deterministic ordering: stop check first, then target.
            if low_j <= stop_price:
                outcome = "LOSS"
                r_multiple = -1.0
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
                "SkipReason": "",
                "R": r_multiple,
            }
        )

    return pd.DataFrame(results)


def summarize_results(results_df: pd.DataFrame) -> Dict[str, float]:
    if results_df.empty:
        return {
            "Executed trades": 0,
            "Skipped signals": 0,
            "Wins": 0,
            "Losses": 0,
            "Unresolved": 0,
            "Win rate": 0.0,
            "Expectancy": 0.0,
            "Profit factor": 0.0,
            "Total R accumulated": 0.0,
        }

    executed = results_df[results_df["Outcome"] != "SKIPPED"].copy()
    skipped = int((results_df["Outcome"] == "SKIPPED").sum())

    total_trades = int(len(executed))
    wins = int((executed["Outcome"] == "WIN").sum()) if total_trades > 0 else 0
    losses = int((executed["Outcome"] == "LOSS").sum()) if total_trades > 0 else 0
    unresolved = int((executed["Outcome"] == "UNRESOLVED").sum()) if total_trades > 0 else 0

    win_rate = (wins / total_trades * 100) if total_trades > 0 else 0.0
    resolved_r = executed["R"].dropna()
    expectancy = float(resolved_r.mean()) if len(resolved_r) > 0 else 0.0

    positive_r_sum = float(executed.loc[executed["R"] > 0, "R"].sum()) if total_trades > 0 else 0.0
    negative_r_sum = float(executed.loc[executed["R"] < 0, "R"].sum()) if total_trades > 0 else 0.0
    if negative_r_sum == 0.0:
        profit_factor = float("inf") if positive_r_sum > 0 else 0.0
    else:
        profit_factor = positive_r_sum / abs(negative_r_sum)

    total_r = float(resolved_r.sum()) if len(resolved_r) > 0 else 0.0

    return {
        "Executed trades": total_trades,
        "Skipped signals": skipped,
        "Wins": wins,
        "Losses": losses,
        "Unresolved": unresolved,
        "Win rate": win_rate,
        "Expectancy": expectancy,
        "Profit factor": profit_factor,
        "Total R accumulated": total_r,
    }

