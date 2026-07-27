from __future__ import annotations

import argparse
import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List

ROOT_DIR = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Step:
    name: str
    script: str


STEPS: List[Step] = [
    Step("phase1_bos", "research/index_legacy_pipeline/phase1_bos_detector.py"),
    Step("phase2_impulse_filter", "research/index_legacy_pipeline/phase2_impulse_filter.py"),
    Step("phase3_retest_tracker", "research/index_legacy_pipeline/phase3_retest_tracker.py"),
    Step("phase4a_pullback", "research/index_legacy_pipeline/phase4a_pullback_trade_simulator.py"),
    Step("phase4b_momentum_1x", "research/index_legacy_pipeline/phase4b_momentum_1x_target_test.py"),
    Step("phase4c_momentum_2x", "research/index_legacy_pipeline/phase4c_momentum_2x_target.py"),
    Step("phase4d_trailing", "research/index_legacy_pipeline/phase4d_momentum_trailing_structure.py"),
    Step("phase4b_regime_analysis", "research/index_legacy_pipeline/phase4b_regime_analysis.py"),
    Step("phase4_distribution_analysis", "research/index_legacy_pipeline/phase4_distribution_analysis.py"),
    Step("phase_pipeline_visualization", "research/index_legacy_pipeline/phase_pipeline_visualization_export.py"),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deterministic orchestrator for legacy research pipeline."
    )
    parser.add_argument(
        "--from-step",
        choices=[step.name for step in STEPS],
        help="Start execution from this step (inclusive).",
    )
    parser.add_argument(
        "--to-step",
        choices=[step.name for step in STEPS],
        help="Stop execution at this step (inclusive).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print the resolved execution plan without running scripts.",
    )
    return parser.parse_args()


def resolve_steps(from_step: str | None, to_step: str | None) -> List[Step]:
    start_idx = 0
    end_idx = len(STEPS) - 1

    if from_step is not None:
        start_idx = next(i for i, step in enumerate(STEPS) if step.name == from_step)
    if to_step is not None:
        end_idx = next(i for i, step in enumerate(STEPS) if step.name == to_step)

    if start_idx > end_idx:
        raise ValueError("--from-step must be earlier than or equal to --to-step")

    return STEPS[start_idx : end_idx + 1]


def run_step(step: Step) -> None:
    script_path = ROOT_DIR / step.script
    if not script_path.exists():
        raise FileNotFoundError(f"Missing step script: {step.script}")

    print(f"[RUN] {step.name} -> {step.script}")
    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        str(ROOT_DIR) if not existing else f"{str(ROOT_DIR)}{os.pathsep}{existing}"
    )
    subprocess.run(
        [sys.executable, str(script_path)],
        check=True,
        cwd=str(ROOT_DIR),
        env=env,
    )


def main() -> int:
    args = parse_args()
    plan = resolve_steps(args.from_step, args.to_step)

    print("Research pipeline execution plan:")
    for idx, step in enumerate(plan, start=1):
        print(f"{idx}. {step.name} ({step.script})")

    if args.dry_run:
        print("Dry-run complete. No scripts executed.")
        return 0

    for step in plan:
        run_step(step)

    print("Research pipeline complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
