from fastapi import FastAPI, HTTPException, status

from app.schemas import FaultReportInput, TriageResult
from app.services import TriageServiceError, run_fault_triage

app = FastAPI(
    title="MaintTriage API",
    description="Industrial fault triage and spare-part recommendation service.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/triage", response_model=TriageResult, status_code=status.HTTP_200_OK)
def triage_fault(report: FaultReportInput) -> TriageResult:
    try:
        return run_fault_triage(report)
    except TriageServiceError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(exc),
        ) from exc
