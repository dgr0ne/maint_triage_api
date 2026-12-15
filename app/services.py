import time
from google import genai
from google.genai import types
from google.genai.errors import APIError

from app.catalog import get_asset_context
from app.config import settings
from app.schemas import FaultReportInput, TriageResult

client = genai.Client(api_key=settings.gemini_api_key)

SYSTEM_INSTRUCTION = (
    "You are an industrial maintenance triage engineer. "
    "Analyze the technician fault note, identify the affected subsystem, "
    "classify severity accurately, list up to 3 probable root causes, "
    "and flag whether Lockout/Tagout (LOTO) is mandatory before inspection. "
    "When verified plant asset records and spare-part SKUs are provided, "
    "ONLY recommend spare parts from that verified list using their exact SKU codes. "
    "If no verified record exists for the asset, return an empty spare_parts list "
    "instead of guessing part numbers."
)


class TriageServiceError(Exception):
    """Raised when upstream LLM triage fails after retries."""


def run_fault_triage(
    report: FaultReportInput,
    max_retries: int = 3,
    base_delay_seconds: float = 1.0,
) -> TriageResult:
    if max_retries < 1:
        raise TriageServiceError("Triage failed: max_retries must be at least 1")

    asset_context = get_asset_context(report.asset_id)
    context_block = (
        f"Verified Plant Record:\n{asset_context}"
        if asset_context
        else "Verified Plant Record: None found in warehouse catalog."
    )

    prompt = (
        f"Asset ID: {report.asset_id}\n"
        f"{context_block}\n"
        f"Technician Note: {report.technician_note}"
    )

    last_error: Exception | None = None

    for attempt in range(1, max_retries + 1):
        try:
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt,
                config=types.GenerateContentConfig(
                    system_instruction=SYSTEM_INSTRUCTION,
                    response_mime_type="application/json",
                    response_schema=TriageResult,
                    temperature=0.1,
                ),
            )

            if response.parsed is not None:
                return response.parsed

            if response.text:
                return TriageResult.model_validate_json(response.text)

            raise TriageServiceError("Model returned an empty response.")

        except TriageServiceError:
            raise
        except APIError as exc:
            last_error = exc
            # Retry only on transient rate-limit (429) or server errors (5xx)
            if exc.code in (429, 500, 502, 503, 504) and attempt < max_retries:
                time.sleep(base_delay_seconds * (2 ** (attempt - 1)))
                continue
            break
        except Exception as exc:
            last_error = exc
            break

    raise TriageServiceError(f"Triage failed after {attempt} attempt(s): {last_error}")
