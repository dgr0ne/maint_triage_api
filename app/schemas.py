from enum import Enum
# pyrefly: ignore[missing-import]
from pydantic import BaseModel, Field


class Severity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    CRITICAL = "critical"


class FaultReportInput(BaseModel):
    asset_id: str = Field(
        ...,
        min_length=3,
        max_length=50,
        examples=["WTG-04-YAW-02"],
        description="Unique equipment or asset tag from CMMS",
    )
    technician_note: str = Field(
        ...,
        min_length=10,
        max_length=1000,
        examples=["Yaw motor #2 tripping on overload; gearbox oil temp at 78C."],
        description="Raw fault observation logged on the shop floor",
    )


class TriageResult(BaseModel):
    subsystem: str = Field(..., description="Affected machine subsystem, e.g. Yaw Drive")
    severity: Severity
    probable_causes: list[str] = Field(..., min_length=1, max_length=3)
    recommended_spare_parts: list[str] = Field(default_factory=list)
    requires_lockout_tagout: bool = Field(
        ...,
        description="True if electrical/mechanical isolation (LOTO) is required before inspection",
    )
