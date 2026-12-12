from datetime import datetime

from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    app_name: str
    version: str
    environment: str
    database_connected: bool
    database_error: str | None = None
    gemini_configured: bool
    timestamp: datetime
