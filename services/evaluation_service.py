import json
import logging
import re
import httpx

from prompts.evaluation_prompts import EVALUATION_SYSTEM_PROMPT, EVALUATION_PROMPT_TEMPLATE
from models.evaluation_schemas import EvaluationResult, EvaluationResponse
from utils.config import settings

logger = logging.getLogger(__name__)


class EvaluationService:
    """
    Sends a completed cosmetic report to GPT-4o for automated
    quality scoring across 7 dimensions.
    """

    BASE_URL = "https://api.openai.com/v1/chat/completions"
    MODEL = "gpt-4o"

    def __init__(self):
        self.api_key = settings.openai_api_key

    async def evaluate_report(self, report_data: dict) -> EvaluationResponse:
        """
        Takes the raw report dict from AnalysisService and returns
        a structured EvaluationResponse with scores and verdict.
        """
        if not self.api_key:
            return EvaluationResponse(
                success=False,
                error="OPENAI_API_KEY not set — cannot run evaluation.",
            )

        report_json_str = json.dumps(report_data, indent=2, ensure_ascii=False)

        prompt = EVALUATION_PROMPT_TEMPLATE.format(report_json=report_json_str)

        payload = {
            "model": self.MODEL,
            "max_tokens": 1024,
            "temperature": 0.1,
            "messages": [
                {"role": "system", "content": EVALUATION_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
        }

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }

        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(self.BASE_URL, json=payload, headers=headers)
        except httpx.TimeoutException:
            return EvaluationResponse(success=False, error="Evaluation request timed out.")
        except Exception as e:
            return EvaluationResponse(success=False, error=f"Network error: {e}")

        if response.status_code != 200:
            return EvaluationResponse(
                success=False,
                error=f"OpenAI API error {response.status_code}: {response.text[:200]}",
            )

        try:
            raw = response.json()["choices"][0]["message"]["content"]
        except (KeyError, IndexError):
            return EvaluationResponse(success=False, error="Unexpected OpenAI response structure.")

        parsed = self._parse_evaluation(raw)
        return parsed

    def _parse_evaluation(self, raw: str) -> EvaluationResponse:
        cleaned = raw.strip()

        # Strip markdown fences
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned).strip()

        # Find JSON object boundaries
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1:
            return EvaluationResponse(
                success=False,
                error=f"No JSON found in evaluation response: {raw[:200]}",
            )
        cleaned = cleaned[start : end + 1]

        try:
            data = json.loads(cleaned)
        except json.JSONDecodeError as e:
            return EvaluationResponse(
                success=False,
                error=f"Failed to parse evaluation JSON: {e}",
            )

        try:
            result = EvaluationResult(**data)
            return EvaluationResponse(success=True, evaluation=result)
        except Exception as e:
            logger.error(f"EvaluationResult parse error: {e}. Data: {data}")
            return EvaluationResponse(
                success=False,
                error=f"Evaluation response had unexpected structure: {e}",
            )