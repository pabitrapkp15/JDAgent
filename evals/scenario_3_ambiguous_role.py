# WARNING: This eval makes a REAL Azure OpenAI API call each time it runs
# (only human input() is mocked). Running it costs real API usage.
"""Eval scenario: graceful handling of an unknown team (Marketing)."""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evals.eval_helpers import print_result, run_agent_with_mocked_input


def main() -> None:
    details = []
    result = None
    try:
        result = run_agent_with_mocked_input(
            role="Regional Growth Lead", team="Marketing", simulated_answer="y"
        )
    except Exception as error:
        details.append(f"run_agent raised an exception: {error!r}")

    if result is not None:
        if result.get("status") != "posted":
            details.append(f"expected status 'posted', got {result.get('status')!r}")

        jd = result.get("jd", "")
        if not isinstance(jd, str) or len(jd) <= 100:
            details.append("expected a non-empty JD of more than 100 characters")

        questions = result.get("questions")
        if not isinstance(questions, list) or not questions:
            details.append("expected a non-empty list of questions")

    passed = not details
    print_result("Scenario 3: Ambiguous Role (unknown team)", passed, details)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
