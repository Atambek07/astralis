"""Каркас FastAPI-приложения ASTRALIS + IMPACT.

Здесь зафиксированы только маршруты и коды ответов.
Бизнес-логика реализуется Backend-agent (SPEC 2).

Все публичные строки (detail, title, description) — на английском.
"""

from __future__ import annotations

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from .schemas import (
    AnomalyManifestEntry,
    AstronautProfile,
    CommDelayProfile,
    DailyTelemetryLog,
    DetectorResult,
    ImpactForecast,
    LaboratoryPanel,
    MedicalGuideline,
    NasaDatasetRecord,
    NasaEvidenceCard,
    NasaStudyRecord,
    PhaseBaseline,
    ProvenanceManifest,
    ProvenanceRecord,
    SbarMedicalReport,
    TriageAssessment,
    TriageProtocol,
)
from .stream_manager import FaultType

# Заглушка для незавершённых маршрутов SPEC 2.
_NOT_IMPLEMENTED = "Not implemented yet — owned by Backend-agent (SPEC 2)."

app = FastAPI(
    title="ASTRALIS + IMPACT API",
    version="0.1.0",
    description=(
        "Autonomous Space Triage & Resilience Analytics + Integrated Medical "
        "Predictive Analytics & Countermeasure Trajectory."
    ),
)

# Локальная разработка: Vite dev-server и офлайн-режим.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# Служебные маршруты
# ---------------------------------------------------------------------------


@app.get("/api/health", tags=["system"])
def health() -> dict[str, str]:
    """Проверка живости сервиса; ответ на английском для жюри."""
    return {"status": "ok", "service": "astralis-impact", "version": app.version}


# ---------------------------------------------------------------------------
# Экипаж, суточные данные, базовые линии
# ---------------------------------------------------------------------------


@app.get("/api/crew", response_model=list[AstronautProfile], tags=["crew"])
def list_crew() -> list[AstronautProfile]:
    """Вернуть профили экипажа из офлайн-бандла."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get(
    "/api/crew/{astronaut_id}/daily",
    response_model=list[DailyTelemetryLog],
    tags=["crew"],
)
def get_daily_telemetry(
    astronaut_id: str,
    from_day: int = Query(default=1, ge=1, le=3650),
    to_day: int = Query(default=180, ge=1, le=3650),
) -> list[DailyTelemetryLog]:
    """Вернуть 180-дневную суточную серию одного члена экипажа."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/baselines", response_model=list[PhaseBaseline], tags=["crew"])
def get_baselines(astronaut_id: str) -> list[PhaseBaseline]:
    """Вернуть базовые линии Phase 1 и Phase 2."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/anomalies", response_model=list[AnomalyManifestEntry], tags=["crew"])
def get_anomaly_manifest() -> list[AnomalyManifestEntry]:
    """Вернуть точные метки времени заложенных аномалий."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


# ---------------------------------------------------------------------------
# Поток телеметрии и управление воспроизведением
# ---------------------------------------------------------------------------


@app.get("/api/stream/{astronaut_id}", tags=["stream"])
def get_stream(
    astronaut_id: str,
    speed: int = Query(default=1, ge=1, le=60),
) -> list[dict[str, object]]:
    """Воспроизвести 60-минутный поток в режиме 1x, 10x или 60x."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/stream/live", tags=["stream"])
def live_stream_sse() -> None:
    """SSE-поток: tick, triage, detector, impact, heartbeat."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.post("/api/stream/control", tags=["stream"])
def control_stream(action: str, speed: int | None = None) -> dict[str, object]:
    """Воспроизведение, пауза, переход к тику или смена скорости."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


# ---------------------------------------------------------------------------
# Сортировка, детекторы, прогноз
# ---------------------------------------------------------------------------


@app.get(
    "/api/triage/{astronaut_id}",
    response_model=TriageAssessment,
    tags=["clinical"],
)
def get_triage(astronaut_id: str) -> TriageAssessment:
    """Вернуть последнюю фазо-зависимую MFI-оценку."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get(
    "/api/detectors/{astronaut_id}",
    response_model=list[DetectorResult],
    tags=["clinical"],
)
def get_detectors(astronaut_id: str) -> list[DetectorResult]:
    """Запустить DET-01 .. DET-07 на текущем тике."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get(
    "/api/impact/{astronaut_id}",
    response_model=ImpactForecast,
    tags=["clinical"],
)
def get_impact_forecast(astronaut_id: str) -> ImpactForecast:
    """Вернуть прогноз +5/+15/+30 мин и траекторию +7/+30/+90 дней."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.post("/api/sbar", response_model=SbarMedicalReport, tags=["clinical"])
def create_sbar_report(
    astronaut_id: str,
    comm_delay_profile: CommDelayProfile,
) -> SbarMedicalReport:
    """Сформировать английский SBAR-пакет с учётом задержки связи."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


# ---------------------------------------------------------------------------
# NASA OSDR: каталог, provenance и состояние офлайн-данных
# ---------------------------------------------------------------------------


@app.get("/api/studies", response_model=list[NasaStudyRecord], tags=["nasa"])
def get_study_catalog() -> list[NasaStudyRecord]:
    """Вернуть проверяемый каталог исследований NASA OSDR."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/datasets", response_model=list[NasaDatasetRecord], tags=["nasa"])
def get_dataset_registry(study_id: str | None = None) -> list[NasaDatasetRecord]:
    """Вернуть реестр датасетов с модальностями и единицами."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/provenance", response_model=ProvenanceManifest, tags=["nasa"])
def get_provenance_manifest() -> ProvenanceManifest:
    """Вернуть манифест происхождения всех данных офлайн-бандла."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/provenance/{provenance_id}", response_model=ProvenanceRecord, tags=["nasa"])
def get_provenance_record(provenance_id: str) -> ProvenanceRecord:
    """Вернуть одну запись происхождения по ID."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/data-status", tags=["nasa"])
def get_data_status() -> dict[str, object]:
    """Вернуть fallback_status, версию бандла и состояние NASA-источников."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


# ---------------------------------------------------------------------------
# Клинический компендиум и офлайн-данные
# ---------------------------------------------------------------------------


@app.get(
    "/api/guidelines",
    response_model=list[MedicalGuideline],
    tags=["knowledge"],
)
def get_guidelines() -> list[MedicalGuideline]:
    """Вернуть структурированный клинический компендиум NASA."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/evidence-cards", response_model=list[NasaEvidenceCard], tags=["knowledge"])
def get_evidence_cards() -> list[NasaEvidenceCard]:
    """Вернуть карточки 'Why This Happens in Space' со ссылками NASA."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/protocols", response_model=list[TriageProtocol], tags=["knowledge"])
def get_triage_protocols() -> list[TriageProtocol]:
    """Вернуть пошаговые протоколы стабилизации для экипажа."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.get("/api/labs", response_model=list[LaboratoryPanel], tags=["knowledge"])
def get_laboratory_panels(astronaut_id: str) -> list[LaboratoryPanel]:
    """Вернуть периодические панели CBC, CMP и цитокинов."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


# ---------------------------------------------------------------------------
# What-If симулятор
# ---------------------------------------------------------------------------


@app.post("/api/simulator/inject", tags=["simulator"])
def inject_fault(fault_type: FaultType, magnitude: float = 1.0) -> dict[str, object]:
    """Включить SPE, отказ CDRA, слэм-сдвиг или пропуск ARED."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)


@app.post("/api/simulator/reset", tags=["simulator"])
def reset_simulator() -> dict[str, object]:
    """Сбросить все инъекции и вернуть поток к базовой линии."""
    raise HTTPException(status_code=501, detail=_NOT_IMPLEMENTED)
