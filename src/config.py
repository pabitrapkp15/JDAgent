"""Shared configuration and Chroma client construction for the JD Agent."""

from pathlib import Path

import chromadb


PROJECT_ROOT = Path(__file__).resolve().parents[1]
CHROMA_DIR = PROJECT_ROOT / ".chroma"
HISTORICAL_JDS_COLLECTION = "historical_jds"


def get_chroma_client() -> chromadb.api.ClientAPI:
    """Return a PersistentClient bound to the shared Chroma directory."""
    return chromadb.PersistentClient(path=str(CHROMA_DIR))
