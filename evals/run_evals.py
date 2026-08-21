"""Run all JD Agent eval scenarios and report a summary.

Each scenario makes real Azure OpenAI API calls; only human input() is mocked.
"""

import subprocess
import sys
from pathlib import Path


EVALS_DIR = Path(__file__).resolve().parent
SCENARIOS = [
    ("Scenario 1: Backend Engineer (Platform)", "scenario_1_backend_engineer.py"),
    ("Scenario 2: Sales Manager (Sales)", "scenario_2_sales_manager.py"),
    ("Scenario 3: Ambiguous Role (unknown team)", "scenario_3_ambiguous_role.py"),
]


def main() -> None:
    results = []
    for name, filename in SCENARIOS:
        print(f"\n===== Running {name} =====")
        completed = subprocess.run([sys.executable, str(EVALS_DIR / filename)])
        results.append((name, completed.returncode == 0))

    passed_count = sum(1 for _, passed in results if passed)
    total = len(results)

    print("\n===== Eval Summary =====")
    for name, passed in results:
        print(f"{'PASS' if passed else 'FAIL'}  {name}")
    print(f"\n{passed_count}/{total} passed")

    sys.exit(0 if passed_count == total else 1)


if __name__ == "__main__":
    main()
