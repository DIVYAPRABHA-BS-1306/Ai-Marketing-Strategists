import logging

from google import genai

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class GeminiService:
    """Wrapper around the Google Gemini API (google-genai SDK).

    Full structured strategy generation methods will be implemented in subsequent phases.
    """

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client: genai.Client | None = None

    @property
    def is_configured(self) -> bool:
        return self._settings.gemini_configured

    @property
    def model_name(self) -> str:
        return self._settings.GEMINI_MODEL

    def get_client(self) -> genai.Client | None:
        if not self.is_configured:
            logger.debug("GEMINI_API_KEY not set; GeminiService running in fallback-ready mode.")
            return None
        if self._client is None:
            self._client = genai.Client(api_key=self._settings.GEMINI_API_KEY)
        return self._client
