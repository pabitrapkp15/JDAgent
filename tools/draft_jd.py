"""Draft a job description from historical examples and team writing rules."""

import json

from src.llm_client import call_claude
from tools.retrieve_historical_jds import normalize_markdown_text


def draft_jd(role: str, team: str, historical_jds: list[dict], style_memory: dict) -> str:
	"""Return a markdown JD informed by, but not copied from, prior JDs."""
	system_prompt = f"""You are an expert technical recruiter drafting a job description.
Write concise markdown for the requested role and team.

Match these team writing requirements exactly:
- Tone: {style_memory['tone']}
- Banned phrases: {', '.join(style_memory['banned_phrases'])}
- Required sections: {', '.join(style_memory['required_sections'])}
- Maximum word count: {style_memory['max_word_count']}
- Special rules: {' '.join(style_memory['special_rules'])}

Use historical JDs only as style and role context; do not copy their wording.
Do not invent company or team facts. Do not fabricate benefits, salary numbers, perks,
technologies, customers, locations, or policies unless provided in style memory or historical JDs.
Return only the finished markdown job description."""
	user_prompt = f"""Draft a job description for:
Role: {role}
Team: {team}

Historical accepted JDs for reference:
{json.dumps(historical_jds, indent=2)}"""
	return normalize_markdown_text(call_claude(system_prompt, user_prompt))
