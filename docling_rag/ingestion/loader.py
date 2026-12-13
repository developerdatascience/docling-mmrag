from __future__ import annotations

import hashlib
import logging
import stat
import time
from collections.abc import Iterable, Iterator
from dataclasses import dataclass, field
from pathlib import Path

from docling.datamodel.base_models import ConversionStatus, FormatToExtensions
from docling.document_converter import DocumentConverter
from docling_core.types.doc.document import DoclingDocument
from docx import Document

from docling_rag.config import Settings, settings as default_settings

log = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS: set[str] = {
    ext.lower() for exts in FormatToExtensions.values() for ext in exts
}

@dataclass
class LoadedDocument:
    """What the rest of the pipeline receives - never the raw ConversionResult."""
    source: Path
    doc_id: str
    document: DoclingDocument | None
    status: str
    seconds: float = 0.0
    from_cache: bool = False
    errors: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return self.document is not None and self.status != ConversionStatus.FAILURE.value


def file_sha256(path: Path, chunk_size: int = 1 << 20) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while block := f.read(chunk_size):
            h.update(block)
    return h.hexdigest()

class DocumentLoader:
    def __init__(
            self,
            converter: DocumentConverter | None = None,
            cfg: Settings = default_settings,
            cache_tag: str = "default",
            use_cache: bool = True
    ) -> None:
        self.converter = converter or DocumentConverter()
        self.cfg = cfg
        self.cache_tag = cache_tag
        self.use_cache = use_cache

    def load(self, source: str | Path) -> LoadedDocument:
        path = Path(source).expanduser().resolve()
        self._validate(path)
        doc_id = file_sha256(path=path)

        cached = self._read_cache(doc_id)
        if cached is not None:
            log.info("cache hit: %s", path.name)
            return LoadedDocument(path, doc_id, cached, "success", from_cache=True)

        start = time.perf_counter()
        result= self.converter.convert(
            path,
            raises_on_error=False,
            max_num_pages=self.cfg.max_num_pages,
            max_file_size=self.cfg.max_file_size_bytes,
        )
        seconds=time.perf_counter() - start

        status = result.status.value
        errors = [e.error_message for e in result.errors]
        document = result.document if result.status != ConversionStatus.FAILURE else None

        if document is not None and status == ConversionStatus.SUCCESS.value:
            self._write_cache(doc_id, document)

        log.info("converted %s in %.2f (%s)", path.name, seconds, status)
        return LoadedDocument(path, doc_id, document, status, seconds, False, errors)



    def _validate(self, path: Path) -> None:
        if not path.exists():
            raise FileNotFoundError(path)
        ext = path.suffix.lstrip(".").lower()
        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"Unsupported file type '.{ext}': {path.name}")

    def _cache_path(self, doc_id:str) -> Path:
        return self.cfg.cache_dir / self.cache_tag / f"{doc_id}.json"

    def _read_cache(self, doc_id:str) -> DoclingDocument | None:
        p = self._cache_path(doc_id)
        if self.use_cache and p.exists():
            return DoclingDocument.load_from_json(p)
        return None

    def _write_cache(self, doc_id: str, document: DoclingDocument) -> None:
        if not self.use_cache:
            return
        p = self._cache_path(doc_id)
        p.parent.mkdir(parents=True, exist_ok=True)
        document.save_as_json(p)


