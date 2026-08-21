"""Ingest supplied historical job descriptions into local Chroma storage."""

import sys
from pathlib import Path

from chromadb.errors import NotFoundError


PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
	sys.path.insert(0, str(PROJECT_ROOT))

from src.config import HISTORICAL_JDS_COLLECTION, get_chroma_client

RAW_JDS_DIR = PROJECT_ROOT / "ingestion" / "data" / "raw_jds"
FILENAME_TO_TEAM = {
	"backend_engineer_1.md": "Platform",
	"sales_manager_1.md": "Sales",
	"data_analyst_1.md": "Data",
	"customer_success_1.md": "Customer Success",
}


def ingest_jds() -> list[dict[str, str]]:
	"""Clear and rebuild the local historical-JD collection."""
	client = get_chroma_client()
	try:
		client.delete_collection(HISTORICAL_JDS_COLLECTION)
	except NotFoundError:
		pass

	collection = client.get_or_create_collection(HISTORICAL_JDS_COLLECTION)
	ingested_documents: list[dict[str, str]] = []

	for jd_path in sorted(RAW_JDS_DIR.glob("*.md")):
		team = FILENAME_TO_TEAM.get(jd_path.name, "unknown")
		if team == "unknown":
			print(f"[ingest warning] No team mapping for {jd_path.name}; using unknown.")

		collection.add(
			ids=[jd_path.stem],
			documents=[jd_path.read_text(encoding="utf-8")],
			metadatas=[{"team": team, "filename": jd_path.name}],
		)
		ingested_documents.append({"filename": jd_path.name, "team": team})

	return ingested_documents


if __name__ == "__main__":
	documents = ingest_jds()
	print(f"Added {len(documents)} historical JD document(s):")
	for document in documents:
		print(f"- {document['filename']} -> {document['team']}")
