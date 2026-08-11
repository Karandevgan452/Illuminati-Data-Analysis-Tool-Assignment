import pytest
from app.tools.sku_analysis import get_top_skus
from app.tools.city_analysis import get_city_revenue_trends
from app.tools.calendar_analysis import get_weekend_weekday_performance, get_festive_performance
from app.tools.registry import get_tool, TOOL_REGISTRY


def test_get_top_skus_tool():
    """Verify Q4 tool returns exact top SKUs by quantity and revenue (Section 18 baselines)."""
    result = get_top_skus(limit=5)

    assert len(result.top_by_quantity) == 5
    assert len(result.top_by_revenue) == 5

    # Quantity top 5
    qty_ids = [s.sku_id for s in result.top_by_quantity]
    assert qty_ids == ["SKU005", "SKU006", "SKU004", "SKU001", "SKU008"]
    assert result.top_by_quantity[0].quantity == 2822
    assert result.top_by_quantity[1].quantity == 2685

    # Revenue top 5
    rev_ids = [s.sku_id for s in result.top_by_revenue]
    assert rev_ids == ["SKU016", "SKU005", "SKU014", "SKU003", "SKU004"]
    assert result.top_by_revenue[0].revenue == pytest.approx(1067518.02, abs=0.01)
    assert result.top_by_revenue[1].revenue == pytest.approx(879559.84, abs=0.01)


def test_get_city_revenue_trends_tool():
    """Verify Q5 tool identifies exact declining cities (Hyderabad and Kolkata) in May-Jul 2026."""
    result = get_city_revenue_trends()

    assert result.period_start == "2026-05"
    assert result.period_end == "2026-07"
    assert len(result.cities) > 0

    declining_names = [c.city for c in result.declining_cities]
    assert sorted(declining_names) == ["Hyderabad", "Kolkata"]

    # Verify percentages
    city_map = {c.city: c for c in result.declining_cities}
    assert city_map["Hyderabad"].pct_change == pytest.approx(-4.0283, abs=0.01)
    assert city_map["Kolkata"].pct_change == pytest.approx(-1.3032, abs=0.01)


def test_get_weekend_weekday_performance_tool():
    """Verify Q6 tool returns exact weekend vs weekday performance matching Section 19 baselines."""
    result = get_weekend_weekday_performance()

    # Weekday
    assert result.weekday.revenue == pytest.approx(9231212.02, abs=0.01)
    assert result.weekday.orders == 13448
    assert result.weekday.aov == pytest.approx(686.4375, abs=0.01)

    # Weekend
    assert result.weekend.revenue == pytest.approx(4380818.03, abs=0.01)
    assert result.weekend.orders == 6552
    assert result.weekend.aov == pytest.approx(668.6230, abs=0.01)


def test_get_festive_performance_tool():
    """Verify Q7 tool returns exact festive period metrics matching Section 20 baselines."""
    result = get_festive_performance()

    assert len(result.festive_periods) == 4
    period_map = {f.festive_period: f for f in result.festive_periods}

    assert "Normal" in period_map
    assert "Pujo" in period_map
    assert "Diwali" in period_map
    assert "New Year" in period_map

    # Normal
    normal = period_map["Normal"]
    assert normal.revenue == pytest.approx(12253305.69, abs=0.01)
    assert normal.orders == 17993
    assert normal.aov == pytest.approx(681.0040, abs=0.01)

    # Pujo
    pujo = period_map["Pujo"]
    assert pujo.revenue == pytest.approx(547354.50, abs=0.01)
    assert pujo.orders == 802

    # Diwali
    diwali = period_map["Diwali"]
    assert diwali.revenue == pytest.approx(508315.50, abs=0.01)
    assert diwali.orders == 761

    # New Year
    new_year = period_map["New Year"]
    assert new_year.revenue == pytest.approx(303054.36, abs=0.01)
    assert new_year.orders == 444


def test_all_q1_to_q7_tools_registered():
    """Verify central tool registry contains all 7 analytical tools."""
    expected_tools = [
        "get_last_3_month_metrics",
        "get_store_rankings",
        "get_channel_performance",
        "get_top_skus",
        "get_city_revenue_trends",
        "get_weekend_weekday_performance",
        "get_festive_performance",
    ]
    for name in expected_tools:
        assert name in TOOL_REGISTRY
        tool_fn = get_tool(name)
        assert callable(tool_fn)
