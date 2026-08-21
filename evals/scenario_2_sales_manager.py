# WARNING: This eval makes a REAL Azure OpenAI API call each time it runs
# (only human input() is mocked). Running it costs real API usage.
"""Eval scenario: drafting and rejecting a Sales manager JD."""

import sys
from pathlib import Path
from unittest.mock import Mock, patch


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import tools.post_to_careers_site as post_module
from evals.eval_helpers import (
    check_banned_phrases,
    check_required_sections,
    print_result,
    run_agent_with_mocked_input,
)
from tools.retrieve_team_style import retrieve_team_style


def main() -> None:
    style = retrieve_team_style("Sales")

    mock_post = Mock()
    with patch.object(post_module, "post_to_careers_site", mock_post):
        result = run_agent_with_mocked_input(
            role="Sales Manager", team="Sales", simulated_answer="n"
        )

    jd = result.get("jd", "")
    missing_sections = check_required_sections(jd, style["required_sections"])
    found_banned = check_banned_phrases(jd, style["banned_phrases"])
    mentions_ote = "OTE" in jd

    details = []
    if result.get("status") != "rejected":
        details.append(f"expected status 'rejected', got {result.get('status')!r}")
    if missing_sections:
        details.append(f"missing required sections: {missing_sections}")
    if found_banned:
        details.append(f"found banned phrases: {found_banned}")
    if not mentions_ote:
        details.append("expected 'OTE' to appear in the JD")
    if mock_post.called:
        details.append("post_to_careers_site was called despite rejection")

    passed = not details
    print_result("Scenario 2: Sales Manager (Sales)", passed, details)
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
