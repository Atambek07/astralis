"""Каталог кандидатных исследований OSDR и их проверка.

Метаданные ниже проверены вручную 2026-11-14 через OSDR GLOpenAPI
(`/osdr/data/osd/meta/<number>`). Проверка НЕ подтверждает наличие файлов,
единиц измерения, временных точек или непрерывной телеметрии: это обязан
сделать Data-agent по фактическим файлам. Реализация — SPEC 1.
"""

from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path

# Корень репозитория для импорта контрактов при прямом запуске.
_PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from backend.app.schemas import VerificationStatus  # noqa: E402

VERIFICATION_STALE_AFTER_DAYS: int = 30
LAST_METADATA_VERIFICATION_UTC: str = "2026-11-14"

# Поля, которые Data-agent обязан проверить по реальным файлам, а не по ID.
REQUIRED_INSPECTION_FIELDS: tuple[str, ...] = (
    "study_metadata",
    "downloadable_files",
    "measurement_types",
    "measurement_units",
    "collection_timepoints",
    "subject_identifiers",
    "redistribution_permission",
)


@dataclass(frozen=True)
class StudyCandidate:
    """Проверенная только по метаданным запись исследования OSDR."""

    study_id: str
    title: str | None
    mission: str | None
    metadata_summary: str | None
    continuous_telemetry_available: bool | None
    verification_status: VerificationStatus
    last_verified_utc: str | None


# Все семь ссылок подтверждены как существующие исследования Inspiration4.
# contents_verified=False: файлы и единицы ещё не инспектированы.
STUDY_CANDIDATES: tuple[StudyCandidate, ...] = (
    StudyCandidate(
        study_id="OSD-569",
        title="Whole Blood Measurements from the SpaceX Inspiration4 Mission (RNA-seq, epitranscriptome, WGS, clonal hematopoiesis, CBC)",
        mission="SpaceX Inspiration4",
        metadata_summary="Whole blood omics and CBC from pre-flight and post-flight timepoints.",
        continuous_telemetry_available=None,
        verification_status=VerificationStatus.VERIFIED_METADATA,
        last_verified_utc=LAST_METADATA_VERIFICATION_UTC,
    ),
    StudyCandidate(
        study_id="OSD-570",
        title="SpaceX Inspiration4 PBMC Profiling: snRNA-seq, snATAC-seq, and T-cell and B-cell repertoire profiling",
        mission="SpaceX Inspiration4",
        metadata_summary="PBMC single-nucleus omics and immune repertoire profiling.",
        continuous_telemetry_available=None,
        verification_status=VerificationStatus.VERIFIED_METADATA,
        last_verified_utc=LAST_METADATA_VERIFICATION_UTC,
    ),
    StudyCandidate(
        study_id="OSD-571",
        title="SpaceX Inspiration4 Plasma Profiling: Proteomics, EVPs, Metabolomics, cfDNA Sequencing and cfRNA Sequencing",
        mission="SpaceX Inspiration4",
        metadata_summary="Plasma proteomics, metabolomics, EVP and cell-free nucleic acid assays.",
        continuous_telemetry_available=None,
        verification_status=VerificationStatus.VERIFIED_METADATA,
        last_verified_utc=LAST_METADATA_VERIFICATION_UTC,
    ),
    StudyCandidate(
        study_id="OSD-572",
        title="SpaceX Inspiration4 Oral, Nasal, and Skin Metagenomic and Metatranscriptomic Microbial Swabs",
        mission="SpaceX Inspiration4",
        metadata_summary="Crew oral, nasal and skin microbiome swabs collected around flight.",
        continuous_telemetry_available=None,
        verification_status=VerificationStatus.VERIFIED_METADATA,
        last_verified_utc=LAST_METADATA_VERIFICATION_UTC,
    ),
    StudyCandidate(
        study_id="OSD-573",
        title="SpaceX Inspiration4 Dragon Capsule Metagenomic and Metatranscriptomic Microbial Swabs",
        mission="SpaceX Inspiration4",
        metadata_summary="Environmental microbial swabs from nine Dragon capsule surfaces.",
        continuous_telemetry_available=None,
        verification_status=VerificationStatus.VERIFIED_METADATA,
        last_verified_utc=LAST_METADATA_VERIFICATION_UTC,
    ),
    StudyCandidate(
        study_id="OSD-575",
        title="SpaceX Inspiration4 Blood Serum Metabolic Panel and Immune/Cardiac Cytokine Arrays (Comprehensive Metabolic Panel and Multiplex)",
        mission="SpaceX Inspiration4",
        metadata_summary="Serum metabolic panel and immune/cardiac cytokine multiplex assays.",
        continuous_telemetry_available=None,
        verification_status=VerificationStatus.VERIFIED_METADATA,
        last_verified_utc=LAST_METADATA_VERIFICATION_UTC,
    ),
    StudyCandidate(
        study_id="OSD-656",
        title="SpaceX Inspiration4 Urine Inflammation Panel (Multiplex, NULISAseq)",
        mission="SpaceX Inspiration4",
        metadata_summary="Urine inflammatory, cytokine and chemokine protein panel.",
        continuous_telemetry_available=None,
        verification_status=VerificationStatus.VERIFIED_METADATA,
        last_verified_utc=LAST_METADATA_VERIFICATION_UTC,
    ),
)

CANDIDATE_STUDY_IDS: tuple[str, ...] = tuple(s.study_id for s in STUDY_CANDIDATES)


def list_candidate_studies() -> list[StudyCandidate]:
    """Вернуть кандидатов без права считать их данные валидными."""
    return list(STUDY_CANDIDATES)


def verify_study_metadata(study_id: str, *, refresh: bool = False) -> StudyCandidate:
    """Перепроверить метаданные через OSDR API и обновить статус."""
    raise NotImplementedError("SPEC 1: implement OSDR metadata verification.")


def refresh_study_catalog() -> list[StudyCandidate]:
    """Обновить каталог всех кандидатов и пометить устаревшие записи."""
    raise NotImplementedError("SPEC 1: implement study catalog refresh.")


def require_file_level_verification(study_id: str) -> bool:
    """Вернуть True, пока файлы, единицы и timepoints не инспектированы."""
    raise NotImplementedError("SPEC 1: implement file-level verification gate.")
