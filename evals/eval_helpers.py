"""Shared helpers for the JD Agent eval scenarios.

Only the human input() call is mocked by these helpers. The LLM call itself is
never mocked, so any scenario that uses run_agent_with_mocked_input makes real
Azure OpenAI API calls.
"""

import sys
from pathlib import Path
from unittest.mock import patch


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


def run_agent_with_mocked_input(role: str, team: str, simulated_answer: str) -> dict:
    """Run the agent with input() forced to return a fixed approval answer."""
    from src.agent import run_agent

    with patch("builtins.input", return_value=simulated_answer):
        return run_agent(role, team)


def check_required_sections(jd_text: str, required_sections: list[str]) -> list[str]:
    """Return required section headers not found in jd_text (case-insensitive)."""
    lowered = jd_text.lower()
    return [section for section in required_sections if section.lower() not in lowered]


def check_banned_phrases(jd_text: str, banned_phrases: list[str]) -> list[str]:
    """Return banned phrases found in jd_text (case-insensitive)."""
    lowered = jd_text.lower()
    return [phrase for phrase in banned_phrases if phrase.lower() in lowered]


def print_result(scenario_name: str, passed: bool, details: list[str]) -> bool:
    """Print a PASS/FAIL line with any failure details and return passed."""
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {scenario_name}")
    if not passed:
        for detail in details:
            print(f"    - {detail}")
    return passed
