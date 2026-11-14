"""Паритет Python <-> TypeScript для MFI и IMPACT (SPEC 2 + SPEC 3).

Владелец: Architect (тест), Backend-agent и Frontend-agent (реализация).
Тест прогоняет одинаковые фикстуры через оба движка и сравнивает числа
с точностью OUTPUT_DECIMALS = 3 (округление half-away-from-zero).
"""

from __future__ import annotations

import pytest

PARITY_TOLERANCE = 1e-3


def test_mfi_python_ts_parity_on_golden_fixtures() -> None:
    """MFI, subscores, fusion delta, and triage status must match exactly."""
    pytest.skip("Scaffold: implemented after SPEC 2 and SPEC 3.")


def test_short_term_forecast_python_ts_parity() -> None:
    """+5/+15/+30 minute predictions must match within 1e-3."""
    pytest.skip("Scaffold: implemented after SPEC 2 and SPEC 3.")


def test_time_to_threshold_python_ts_parity() -> None:
    """Time-to-Threshold values must match exactly (integer seconds)."""
    pytest.skip("Scaffold: implemented after SPEC 2 and SPEC 3.")


def test_long_term_trajectory_python_ts_parity() -> None:
    """VO2max, radiation, and SANS projections must match within 1e-3."""
    pytest.skip("Scaffold: implemented after SPEC 2 and SPEC 3.")


def test_rounding_rule_is_half_away_from_zero() -> None:
    """Both engines must round output to 3 decimals using the same rule."""
    pytest.skip("Scaffold: implemented after SPEC 2 and SPEC 3.")
