"""Реестр доказательств и происхождения.

Каждая измеренная величина и каждый производный признак получают
ProvenanceRecord. SYNTHETIC-записи не могут ссылаться на NASA study/subject.
Реализация — Data-agent (SPEC 1).
"""

from __future__ import annotations

import sys
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import (  # noqa: E402
    FallbackStatus,
    ProvenanceManifest,
    ProvenanceRecord,
    SourceType,
    VerificationStatus,
)

PROVENANCE_MANIFEST_FILENAME: str = "provenance_manifest.json"
EVIDENCE_REGISTRY_FILENAME: str = "evidence_registry.json"
MIN_CONFIDENCE_FOR_CLINICAL_USE: float = 0.60


class EvidenceRegistry:
    """In-memory реестр provenance-записей с экспортом в офлайн-бандл."""

    def __init__(self, bundle_id: str) -> None:
        self.bundle_id = bundle_id
        self.records: dict[str, ProvenanceRecord] = {}
        self.fallback_status: FallbackStatus = FallbackStatus.NONE

    def register(self, record: ProvenanceRecord) -> None:
        """Добавить запись; дубликаты provenance_id запрещены."""
        raise NotImplementedError("SPEC 1: implement provenance registration.")

    def get(self, provenance_id: str) -> ProvenanceRecord | None:
        """Вернуть запись по ID или None."""
        raise NotImplementedError("SPEC 1: implement provenance lookup.")

    def link_derived(self, child_id: str, parent_ids: list[str]) -> None:
        """Связать производный признак с исходными записями."""
        raise NotImplementedError("SPEC 1: implement derived provenance links.")

    def validate_record(self, record: ProvenanceRecord) -> list[str]:
        """Проверить обязательные поля и запрет выдуманных NASA-значений."""
        raise NotImplementedError("SPEC 1: implement provenance validation.")

    def mark_fallback(self, status: FallbackStatus) -> None:
        """Зафиксировать деградацию источника для manifest.fallback_status."""
        raise NotImplementedError("SPEC 1: implement fallback marking.")

    def export_manifest(
        self,
        destination: Path,
        *,
        manifest_version: str = "1.0.0",
    ) -> ProvenanceManifest:
        """Экспортировать ProvenanceManifest в JSON."""
        raise NotImplementedError("SPEC 1: implement provenance manifest export.")

    def verification_status_for(self, study_id: str | None) -> VerificationStatus:
        """Вернуть статус проверки источника, не повышая его без оснований."""
        raise NotImplementedError("SPEC 1: implement verification status lookup.")


def source_type_requires_nasa_fields(source_type: SourceType) -> bool:
    """True для NASA_REAL/NASA_DERIVED, False для SYNTHETIC."""
    raise NotImplementedError("SPEC 1: implement source-type field requirements.")
