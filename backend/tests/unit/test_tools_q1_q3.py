import pytest
from app.tools.overall_metrics import get_last_3_month_metrics
from app.tools.store_analysis import get_store_rankings
from app.tools.channel_analysis import get_channel_performance
from app.tools.registry import get_tool, TOOL_REGISTRY


def test_get_last_3_month_metrics_tool():
    """Verify Q1 tool returns accurate metrics for last 3 months."""
    result = get_last_3_month_metrics()

    assert result.period_start == "2026-05"
    assert result.period_end == "2026-07"
    assert result.total_revenue == pytest.approx(3356930.68, abs=0.01)
    assert result.total_orders == 4930
    assert result.avg_order_value == pytest.approx(680.9190, abs=0.01)
    assert len(result.monthly_breakdown) == 3

    months = [m.month for m in result.monthly_breakdown]
    assert months == ["2026-05", "2026-06", "2026-07"]


def test_get_store_rankings_tool():
    """Verify Q2 tool returns exact top 5 and bottom 5 stores matching Section 18 baselines."""
    result = get_store_rankings(limit=5)

    assert len(result.top_stores) == 5
    assert len(result.bottom_stores) == 5

    top_ids = [s.store_id for s in result.top_stores]
    assert top_ids == ["ST004", "ST034", "ST022", "ST027", "ST041"]

    assert result.top_stores[0].revenue == pytest.approx(396243.75, abs=0.01)
    assert result.top_stores[1].revenue == pytest.approx(365865.15, abs=0.01)

    bottom_ids = [s.store_id for s in result.bottom_stores]
    assert bottom_ids == ["ST019", "ST007", "ST033", "ST008", "ST040"]

    assert result.bottom_stores[0].revenue == pytest.approx(173906.36, abs=0.01)
    assert result.bottom_stores[1].revenue == pytest.approx(196251.44, abs=0.01)


def test_get_channel_performance_tool():
    """Verify Q3 tool returns exact channel performance metrics matching Section 18 baselines."""
    result = get_channel_performance()

    assert len(result.channels) == 4
    channel_map = {c.channel: c for c in result.channels}

    assert "Dine-in" in channel_map
    assert "Swiggy" in channel_map
    assert "Takeaway" in channel_map
    assert "Zomato" in channel_map

    # Dine-in
    dine_in = channel_map["Dine-in"]
    assert dine_in.revenue == pytest.approx(3534352.48, abs=0.01)
    assert dine_in.orders == 5285
    assert dine_in.aov == pytest.approx(668.7517, abs=0.01)

    # Swiggy
    swiggy = channel_map["Swiggy"]
    assert swiggy.revenue == pytest.approx(3574472.92, abs=0.01)
    assert swiggy.orders == 5164

    # Takeaway
    takeaway = channel_map["Takeaway"]
    assert takeaway.revenue == pytest.approx(2852041.89, abs=0.01)
    assert takeaway.orders == 4264

    # Zomato
    zomato = channel_map["Zomato"]
    assert zomato.revenue == pytest.approx(3651162.76, abs=0.01)
    assert zomato.orders == 5287


def test_tool_registry():
    """Verify tool registry lookup."""
    assert "get_last_3_month_metrics" in TOOL_REGISTRY
    assert "get_store_rankings" in TOOL_REGISTRY
    assert "get_channel_performance" in TOOL_REGISTRY

    tool_fn = get_tool("get_store_rankings")
    assert callable(tool_fn)
