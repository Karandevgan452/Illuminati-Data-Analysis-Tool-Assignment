import pytest
from app.tools.root_cause import find_consistently_declining_stores, analyze_store_drivers
from app.tools.registry import get_tool, TOOL_REGISTRY


def test_find_consistently_declining_stores_exact_9_stores():
    """Verify Q8 tool detects exactly 9 consistently declining stores matching Section 18 baselines."""
    result = find_consistently_declining_stores()

    assert result.period_start == "2026-05"
    assert result.period_end == "2026-07"
    assert result.total_declining_stores == 9
    assert len(result.declining_stores) == 9

    declining_ids = [s.store_id for s in result.declining_stores]
    expected_ids = ["ST039", "ST042", "ST030", "ST015", "ST011", "ST010", "ST016", "ST007", "ST002"]
    assert declining_ids == expected_ids

    # ST039 is the strongest decline
    st039 = result.declining_stores[0]
    assert st039.store_id == "ST039"
    assert st039.pct_change == pytest.approx(-41.3718, abs=0.01)

    # Monotonicity check for each store
    for store in result.declining_stores:
        assert store.may_revenue > store.june_revenue
        assert store.june_revenue > store.july_revenue
        assert store.pct_change < 0.0


def test_analyze_store_drivers_st039():
    """Verify Q8 driver analysis tool for ST039 returns multi-dimensional evidence breakdown."""
    result = analyze_store_drivers("ST039")

    assert result.store_id == "ST039"
    assert result.may_revenue > result.june_revenue
    assert result.june_revenue > result.july_revenue
    assert result.revenue_pct_change == pytest.approx(-41.37, abs=0.1)

    assert len(result.channel_trends) > 0
    assert len(result.top_declining_skus) > 0
    assert len(result.promo_trends) == 3
    assert len(result.primary_observed_driver) > 0


def test_q8_tools_registered():
    """Verify both Q8 tools are registered in central registry."""
    assert "find_consistently_declining_stores" in TOOL_REGISTRY
    assert "analyze_store_drivers" in TOOL_REGISTRY

    fn1 = get_tool("find_consistently_declining_stores")
    fn2 = get_tool("analyze_store_drivers")

    assert callable(fn1)
    assert callable(fn2)
