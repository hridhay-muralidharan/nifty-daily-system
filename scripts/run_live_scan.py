from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]
STEPS = [
    ("update_2026_data", "live/update_2026_data.py"),
    ("live_scan", "live/live_scan.py"),
]


def run_step(name: str, rel_script: str) -> None:
    script_path = ROOT_DIR / rel_script
    if not script_path.exists():
        raise FileNotFoundError(f"Missing script for step '{name}': {rel_script}")

    env = os.environ.copy()
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = str(ROOT_DIR) if not existing else f"{ROOT_DIR}{os.pathsep}{existing}"

    print(f"[RUN] {name} -> {rel_script}")
    subprocess.run([sys.executable, str(script_path)], check=True, cwd=str(ROOT_DIR), env=env)


def main() -> int:
    print("Live scan execution plan:")
    for i, (name, script) in enumerate(STEPS, start=1):
        print(f"{i}. {name} ({script})")

    for name, script in STEPS:
        run_step(name, script)

    print("Live scan pipeline complete.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

