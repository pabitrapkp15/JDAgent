"""Generate role-specific screening questions from a drafted JD."""

import re

from src.llm_client import call_claude


def generate_screening_questions(
	role: str, draft_jd: str, num_questions: int = 5
) -> list[str]:
	"""Return normalized, requirements-focused screening questions."""
	if num_questions < 1:
		return []

	system_prompt = f"""You are a recruiting specialist. Generate exactly {num_questions}
role-specific screening questions for a {role}. Ground every question in the
requirements and responsibilities in the supplied job description; do not use generic
questions. Return one question per line with no heading or explanatory text."""
	user_prompt = f"""Job description:
{draft_jd}"""
	response = call_claude(system_prompt, user_prompt)
	questions = []
	for line in response.splitlines():
		question = re.sub(r"^\s*(?:[-*+]|\d+[.)])\s*", "", line).strip()
		if question:
			questions.append(question)
	return questions[:num_questions]
