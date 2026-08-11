"""Central tool registry mapping tool names to callable execution functions."""

from typing import Any, Callable
from app.tools.overall_metrics import get_last_3_month_metrics
from app.tools.store_analysis import get_store_rankings
from app.tools.channel_analysis import get_channel_performance

TOOL_REGISTRY: dict[str, Callable[..., Any]] = {
    "get_last_3_month_metrics": get_last_3_month_metrics,
    "get_store_rankings": get_store_rankings,
    "get_channel_performance": get_channel_performance,
}


def get_tool(name: str) -> Callable[..., Any]:
    """Retrieves a registered analytical tool by name."""
    if name not in TOOL_REGISTRY:
        raise ValueError(f"Tool '{name}' is not registered in TOOL_REGISTRY.")
    return TOOL_REGISTRY[name]


def register_tool(name: str, fn: Callable[..., Any]) -> None:
    """Registers a new tool into the registry."""
    TOOL_REGISTRY[name] = fn
