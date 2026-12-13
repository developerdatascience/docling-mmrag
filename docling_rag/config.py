"""
Central configuration for the whole RAG system.

Every module reads its settings from here, so changing a path or a model
later means editing one place. We keep it a plain dataclass for now;
later lessons add fields (OCR, VLM, embedding model, vector store, LLM).
"""

from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

@dataclass
class Settings:
    data_dir: Path = PROJECT_ROOT / "data"
    raw_dir: Path = field(default=None)
    cache_dir: Path = field(default=None)

    max_num_pages: int = 300
    max_file_size_mb: int = 100

    def __post_init__(self) -> None:
        self.raw_dir = self.raw_dir or self.data_dir / "raw"
        self.cache_dir = self.cache_dir or self.data_dir / "cache"
        for d in (self.raw_dir, self.cache_dir):
            d.mkdir(parents=True, exist_ok=True)

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024


settings = Settings()