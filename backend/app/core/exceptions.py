"""Domain exceptions."""


class UpstreamServiceError(Exception):
    """Raised when an upstream provider (Open-Meteo) fails or is unreachable."""

    def __init__(self, service: str, detail: str) -> None:
        self.service = service
        self.detail = detail
        super().__init__(f"{service}: {detail}")


class AssistantNotConfiguredError(Exception):
    """Raised when the LLM assistant credentials are incomplete."""
