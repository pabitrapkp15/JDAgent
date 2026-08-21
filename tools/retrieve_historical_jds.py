"""Retrieve historical job descriptions from the local Chroma collection."""

import sys
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from src.config import HISTORICAL_JDS_COLLECTION, get_chroma_client


def normalize_markdown_text(text: str) -> str:
	"""Join hard-wrapped lines within a paragraph into single spaces.

	A single newline between two plain-text lines is treated as a soft wrap
	and replaced with one space. Blank lines (paragraph breaks), markdown
	headers (lines starting with '#'), and markdown bullets (lines starting
	with '-' or '*') are preserved on their own lines; a plain continuation
	line is never merged into a header.
	"""
	result: list[str] = []
	for line in text.split("\n"):
		stripped = line.strip()
		is_structural = (
			stripped == ""
			or stripped.startswith("#")
			or stripped.startswith("- ")
			or stripped.startswith("* ")
			or stripped in ("-", "*")
		)
		if result and not is_structural:
			previous = result[-1].strip()
			previous_is_header_or_blank = previous == "" or previous.startswith("#")
			if not previous_is_header_or_blank:
				result[-1] = f"{result[-1].rstrip()} {stripped}"
				continue
		result.append(line)
	return "\n".join(result)


def retrieve_historical_jds(role: str, team: str, k: int = 3) -> list[dict]:
	"""Return the most relevant historical JDs, preferring the requested team."""
	if k < 1:
		return []

	client = get_chroma_client()
	collection = client.get_or_create_collection(HISTORICAL_JDS_COLLECTION)
	team_matches = collection.get(where={"team": team}, include=["metadatas"])
	where = {"team": team} if team_matches["ids"] else None
	available_documents = len(team_matches["ids"]) if where else collection.count()

	if available_documents == 0:
		return []

	results = collection.query(
		query_texts=[f"Role: {role}\nTeam: {team}"],
		n_results=min(k, available_documents),
		where=where,
		include=["documents", "metadatas"],
	)

	documents = results["documents"][0]
	metadatas = results["metadatas"][0]
	return [
		{"content": normalize_markdown_text(content), "metadata": metadata}
		for content, metadata in zip(documents, metadatas, strict=True)
	]
