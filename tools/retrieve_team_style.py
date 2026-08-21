"""Load team-specific writing rules for job-description generation."""

import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
TEAM_STYLE_PATH = PROJECT_ROOT / "ingestion" / "data" / "team_style_memory.json"
DEFAULT_STYLE = {
	"tone": "Clear, specific, and professional.",
	"banned_phrases": ["rockstar", "ninja"],
	"required_sections": ["About the Role", "Responsibilities", "Requirements"],
	"max_word_count": 350,
	"special_rules": ["Do not invent company facts, benefits, compensation, or perks."],
}


def retrieve_team_style(team: str) -> dict:
	"""Return an exact team style entry or a safe default for unknown teams."""
	with TEAM_STYLE_PATH.open(encoding="utf-8") as style_file:
		team_styles = json.load(style_file)

	if team not in team_styles:
		print(f"[team style warning] No style memory found for team: {team}")
		return DEFAULT_STYLE.copy()

	return team_styles[team]
