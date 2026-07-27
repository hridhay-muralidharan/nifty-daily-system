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
class ValidationStep:
    name: str
    script: str
    required: bool = True


STEPS: List[ValidationStep] = [
    ValidationStep(
        "phase4c_is_oos_validation",
        "research/index_legacy_pipeline/phase4c_out_of_sample_validation.py",
        True,
    ),
    ValidationStep(
        "phase4c_stock_suitability",
        "research/phase4c_momentum_2x/stock_suitability_runner.py",
        False,
    ),
    ValidationStep(
        "phase4c_next_open_oos_band_test",
        "research/phase4c_momentum_2x/next_open_band_oos_test.py",
        False,
    ),
    ValidationStep(
        "phase4c_next_open_stock_suitability",
        "research/phase4c_momentum_2x/stock_suitability_runner_next_open.py",
        False,
    ),
    ValidationStep(
        "phase4c_next_open_per_signal_pnl",
        "research/phase4c_momentum_2x/per_signal_pnl_runner_next_open.py",
        False,
    ),
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Deterministic orchestrator for validation workflows."
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print execution plan without running scripts.",
    )
    parser.add_argument(
        "--strict-optional",
        action="store_true",
        help="Treat optional validation steps as required.",
    )
    return parser.parse_args()


def run_step(step: ValidationStep, strict_optional: bool) -> None:
    script_path = ROOT_DIR / step.script
    must_exist = step.required or strict_optional

    if not script_path.exists():
        if must_exist:
            raise FileNotFoundError(f"Missing validation step script: {step.script}")
        print(f"[SKIP] {step.name} -> {step.script} (not implemented yet)")
        return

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

    print("Validation pipeline execution plan:")
    for idx, step in enumerate(STEPS, start=1):
        requirement = "required" if step.required else "optional"
        print(f"{idx}. {step.name} ({step.script}) [{requirement}]")

    if args.dry_run:
        print("Dry-run complete. No scripts executed.")
        return 0

    for step in STEPS:
        run_step(step, strict_optional=args.strict_optional)

    print("Validation pipeline complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
