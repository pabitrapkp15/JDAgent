"""Orchestrate JD drafting and require human approval before mock publishing."""

import argparse
import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from tools.draft_jd import draft_jd
from tools.generate_screening_questions import generate_screening_questions
from tools.post_to_careers_site import post_to_careers_site
from tools.retrieve_historical_jds import retrieve_historical_jds
from tools.retrieve_team_style import retrieve_team_style

if sys.platform == "win32":
	sys.stdout.reconfigure(encoding="utf-8")


def run_agent(role: str, team: str) -> dict:
	"""Draft a JD, collect a blocking human decision, and post only if approved."""
	historical_jds = retrieve_historical_jds(role, team)
	style_memory = retrieve_team_style(team)
	drafted_jd = draft_jd(role, team, historical_jds, style_memory)
	questions = generate_screening_questions(role, drafted_jd)

	print("\nDraft JD:\n")
	print(drafted_jd)
	print("\nScreening Questions:")
	for index, question in enumerate(questions, start=1):
		print(f"{index}. {question}")

	approval = input("Approve this JD for posting? [y/n]: ").strip().lower()
	if approval == "y":
		result = post_to_careers_site(drafted_jd, questions, approved=True)
		print(result)
		return result

	print("Rejected by human reviewer. No post made.")
	return {"status": "rejected", "jd": drafted_jd, "questions": questions}


if __name__ == "__main__":
	parser = argparse.ArgumentParser(description="Draft and review a job description.")
	parser.add_argument("--role", required=True, help="Role to draft a JD for")
	parser.add_argument("--team", required=True, help="Team the role belongs to")
	arguments = parser.parse_args()
	run_agent(arguments.role, arguments.team)
