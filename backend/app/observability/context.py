"""Context variable management for tracing request_id and agent_run_id across threads and async tasks."""

import contextvars

request_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar("request_id", default="")
agent_run_id_ctx: contextvars.ContextVar[str] = contextvars.ContextVar("agent_run_id", default="")


def set_request_context(request_id: str, agent_run_id: str | None = None) -> None:
    """Sets the request and agent run IDs for the current context."""
    request_id_ctx.set(request_id)
    if agent_run_id:
        agent_run_id_ctx.set(agent_run_id)


def get_request_context() -> dict[str, str]:
    """Returns current request context dictionary."""
    return {
        "request_id": request_id_ctx.get(""),
        "agent_run_id": agent_run_id_ctx.get(""),
    }
