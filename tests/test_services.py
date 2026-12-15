import os

os.environ.setdefault("GEMINI_API_KEY", "test-key")

from app.schemas import FaultReportInput, TriageResult
from app import services
from app.catalog import get_asset_context


class EmptyResponse:
    parsed = None
    text = None


def test_empty_response_preserves_service_error(monkeypatch):
    monkeypatch.setattr(
        services.client.models,
        "generate_content",
        lambda **_: EmptyResponse(),
    )

    report = FaultReportInput(
        asset_id="WTG-04-YAW-02",
        technician_note="Yaw motor #2 tripping on overload.",
    )

    try:
        services.run_fault_triage(report)
    except services.TriageServiceError as exc:
        assert str(exc) == "Model returned an empty response."
    else:
        raise AssertionError("Expected TriageServiceError")


def test_asset_catalog_returns_verified_spares():
    context = get_asset_context("wtg-04-yaw-02")

    assert context is not None
    assert context["equipment_name"] == "Nacelle Yaw Drive Assembly #2"
    assert context["verified_spares"][0]["sku"] == "YAW-MTR-4.5KW"
