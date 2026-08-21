# WARNING: This eval makes a REAL Azure OpenAI API call each time it runs
# (only human input() is mocked). Running it costs real API usage.
"""Eval scenario: drafting and approving a Platform backend engineer JD."""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from evals.eval_helpers import (
    check_banned_phrases,
    check_required_sections,
    print_result,
    run_agent_with_mocked_input,
)
from tools.retrieve_team_style import retrieve_team_style


def main() -> None:
    style = retrieve_team_style("Platform")
    result = run_agent_with_mocked_input(
        role="Senior Backend Engineer", team="Platform", simulated_answer="y"
    )

    jd = result.get("jd", "")
    missing_sections = check_required_sections(jd, style["required_sections"])
    found_banned = check_banned_phrases(jd, style["banned_phrases"])
    mentions_on_call = "on-call" in jd.lower() or "on call" in jd.lower()

    details = []
    if result.get("status") != "posted":
        details.append(f"expected status 'posted', got {result.get('status')!r}")
    if missing_sections:
        details.append(f"missing required sections: {missing_sections}")
    if found_banned:
        details.append(f"found banned phrases: {found_banned}")
    if not mentions_on_call:
        details.append("expected an on-call mention in the JD")

    passed = not details
    print_result("Scenario 1: Backend Engineer (Platform)", passed, details)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
