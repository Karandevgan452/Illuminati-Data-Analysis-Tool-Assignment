import json
from typing import Any
import structlog
from groq import Groq
from app.core.config import settings
from app.core.errors import LLMExecutionError

logger = structlog.get_logger(__name__)


class GroqClient:
    """Client for Groq LLM services with support for structured outputs and mock fallback."""

    def __init__(self, api_key: str | None = None, model: str | None = None):
        self.api_key = api_key or settings.GROQ_API_KEY
        self.model = model or settings.GROQ_MODEL
        self._is_dummy = self.api_key.startswith("gsk_dummy") or not self.api_key

        if not self._is_dummy:
            self.client = Groq(api_key=self.api_key)
        else:
            self.client = None

    def generate_completion(
        self,
        prompt: str,
        system_prompt: str | None = None,
        json_mode: bool = True,
        temperature: float = 0.0,
    ) -> str:
        """Sends a completion request to Groq LLM. In mock/dummy mode, returns deterministic response."""
        if self._is_dummy or self.client is None:
            logger.info("llm.mock_fallback_triggered", model="mock", prompt_preview=prompt[:100])
            return self._mock_completion(prompt, json_mode)

        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})

        user_content = prompt
        if json_mode:
            combined_text = (system_prompt or "") + " " + prompt
            if "json" not in combined_text.lower():
                user_content = f"{prompt}\n\nPlease respond in valid JSON format."

        messages.append({"role": "user", "content": user_content})

        logger.info(
            "llm.request_initiated",
            model=self.model,
            json_mode=json_mode,
            prompt_preview=user_content[:150],
        )

        try:
            kwargs: dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
            }
            if json_mode:
                kwargs["response_format"] = {"type": "json_object"}

            response = self.client.chat.completions.create(**kwargs)
            content = response.choices[0].message.content
            if not content:
                raise LLMExecutionError("Empty content returned from Groq API")

            usage = getattr(response, "usage", None)
            logger.info(
                "llm.response_received",
                model=self.model,
                response_content=content,
                prompt_tokens=getattr(usage, "prompt_tokens", None),
                completion_tokens=getattr(usage, "completion_tokens", None),
                total_tokens=getattr(usage, "total_tokens", None),
            )
            return content
        except Exception as e:
            logger.error("llm.request_failed", model=self.model, error=str(e))
            if json_mode:
                # Attempt fallback or re-raise
                raise LLMExecutionError(f"Groq API completion failed: {e}")
            raise LLMExecutionError(f"Groq API error: {e}")


    def generate_json(
        self,
        prompt: str,
        system_prompt: str | None = None,
        temperature: float = 0.0,
    ) -> dict[str, Any]:
        """Requests a JSON completion and parses it into a Python dictionary."""
        content = self.generate_completion(prompt, system_prompt, json_mode=True, temperature=temperature)
        try:
            return json.loads(content)
        except json.JSONDecodeError as e:
            raise LLMExecutionError(f"Failed to parse JSON response from Groq LLM: {e}", details={"content": content})

    def _mock_completion(self, prompt: str, json_mode: bool) -> str:
        """Deterministic mock responses for unit testing and offline development."""
        lower_p = prompt.lower()

        # Orchestrator plan mocks (order specific checks before general ones)
        if "consistently declined" in lower_p:
            return json.dumps({
                "intent": "STORE_ROOT_CAUSE",
                "selected_tools": ["find_consistently_declining_stores"],
                "requires_investigation": True
            })
        elif "top 5 and bottom 5 stores" in lower_p or ("top 5" in lower_p and "store" in lower_p):
            return json.dumps({
                "intent": "STORE_RANKING",
                "selected_tools": ["get_store_rankings"],
                "requires_investigation": False
            })
        elif "city" in lower_p or "decline" in lower_p:
            return json.dumps({
                "intent": "CITY_TRENDS",
                "selected_tools": ["get_city_revenue_trends"],
                "requires_investigation": False
            })
        elif "total revenue" in lower_p or "last 3 months" in lower_p:
            return json.dumps({
                "intent": "OVERALL_METRICS",
                "selected_tools": ["get_last_3_month_metrics"],
                "requires_investigation": False
            })
        elif "channel" in lower_p or "swiggy" in lower_p:
            return json.dumps({
                "intent": "CHANNEL_PERFORMANCE",
                "selected_tools": ["get_channel_performance"],
                "requires_investigation": False
            })
        elif "sku" in lower_p or "top 5 sku" in lower_p:
            return json.dumps({
                "intent": "SKU_PERFORMANCE",
                "selected_tools": ["get_top_skus"],
                "requires_investigation": False
            })
        elif "weekend" in lower_p or "weekday" in lower_p:
            return json.dumps({
                "intent": "WEEKEND_WEEKDAY",
                "selected_tools": ["get_weekend_weekday_performance"],
                "requires_investigation": False
            })
        elif "festive" in lower_p or "diwali" in lower_p or "pujo" in lower_p:
            return json.dumps({
                "intent": "FESTIVE_PERFORMANCE",
                "selected_tools": ["get_festive_performance"],
                "requires_investigation": False
            })

        # General insight synthesis mock
        if json_mode:
            return json.dumps({
                "headline": "Analysis result generated successfully",
                "answer": "Based on the verified dataset calculations, the requested metrics have been computed.",
                "key_takeaways": [
                    {"title": "Data Grounded", "text": "All metrics match tool outputs."}
                ]
            })

        return "Based on verified analytical calculations, the requested data has been processed."


# Global singleton instance
_groq_client_instance: GroqClient | None = None


def get_groq_client(api_key: str | None = None, model: str | None = None) -> GroqClient:
    """Returns singleton instance of GroqClient."""
    global _groq_client_instance
    if _groq_client_instance is None or api_key is not None or model is not None:
        _groq_client_instance = GroqClient(api_key, model)
    return _groq_client_instance
