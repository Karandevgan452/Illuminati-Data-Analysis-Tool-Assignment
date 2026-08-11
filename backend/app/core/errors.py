class QuickBiteError(Exception):
    """Base exception for QuickBite application."""
    def __init__(self, message: str, details: dict | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class DatasetValidationError(QuickBiteError):
    """Raised when data quality or schema validation fails."""
    pass


class ToolExecutionError(QuickBiteError):
    """Raised when an analytical tool fails during execution."""
    pass


class LLMExecutionError(QuickBiteError):
    """Raised when Groq/LLM call fails or returns unparseable content."""
    pass


class AgentExecutionError(QuickBiteError):
    """Raised when agent workflow or tool planning fails."""
    pass
