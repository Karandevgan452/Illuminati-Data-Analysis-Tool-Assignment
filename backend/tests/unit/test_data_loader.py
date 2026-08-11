import pytest
import pandas as pd
import duckdb
from app.core.errors import DatasetValidationError
from app.data.loader import DataLoader, get_data_loader
from app.data.quality import DataQualityValidator, validate_dataset


def test_data_loader_loads_sheets():
    """Verify DataLoader successfully loads all required sheets."""
    loader = get_data_loader()
    dfs = loader.load_sheets()

    expected_sheets = [
        "README",
        "Store_Master",
        "Product_Master",
        "Customer_Master",
        "Promotions",
        "Calendar",
        "Orders",
        "Order_Details",
        "Glossary",
    ]
    for sheet in expected_sheets:
        assert sheet in dfs
        assert isinstance(dfs[sheet], pd.DataFrame)


def test_data_loader_exact_row_counts():
    """Verify regression baseline row counts for all sheets."""
    loader = get_data_loader()
    dfs = loader.load_sheets()

    assert len(dfs["Store_Master"]) == 50
    assert len(dfs["Product_Master"]) == 30
    assert len(dfs["Customer_Master"]) == 5000
    assert len(dfs["Promotions"]) == 6
    assert len(dfs["Calendar"]) == 365
    assert len(dfs["Orders"]) == 20000
    assert len(dfs["Order_Details"]) == 49834


def test_quality_validation_passes_on_dataset():
    """Verify all 10 quality checks pass on the standard workbook."""
    loader = get_data_loader()
    dfs = loader.load_sheets()

    assert validate_dataset(dfs) is True


def test_duckdb_registration():
    """Verify DataFrames are properly registered into DuckDB."""
    loader = get_data_loader()
    conn = loader.register_in_duckdb()

    res = conn.execute("SELECT COUNT(*) FROM Orders").fetchone()
    assert res is not None
    assert res[0] == 20000

    res_stores = conn.execute("SELECT COUNT(*) FROM Store_Master").fetchone()
    assert res_stores is not None
    assert res_stores[0] == 50


def test_quality_validation_fails_on_missing_sheet():
    """Verify validation fails fast when a required sheet is missing."""
    dfs = {"Store_Master": pd.DataFrame()}
    validator = DataQualityValidator(dfs)
    with pytest.raises(DatasetValidationError) as exc:
        validator.validate_all()
    assert "Missing required sheets" in str(exc.value)


def test_quality_validation_fails_on_duplicate_pk():
    """Verify validation fails fast when duplicate primary keys exist."""
    loader = get_data_loader()
    dfs = dict(loader.load_sheets())

    # Inject duplicate STORE_ID
    store_df = dfs["Store_Master"].copy()
    store_df = pd.concat([store_df, store_df.iloc[[0]]], ignore_index=True)
    dfs["Store_Master"] = store_df

    validator = DataQualityValidator(dfs)
    with pytest.raises(DatasetValidationError) as exc:
        validator.validate_all()
    assert "Duplicate primary key values" in str(exc.value)


def test_quality_validation_fails_on_invalid_fk():
    """Verify validation fails fast when foreign keys are broken."""
    loader = get_data_loader()
    dfs = dict(loader.load_sheets())

    # Inject invalid STORE_ID in Orders
    orders_df = dfs["Orders"].copy()
    orders_df.loc[0, "STORE_ID"] = "NON_EXISTENT_STORE"
    dfs["Orders"] = orders_df

    validator = DataQualityValidator(dfs)
    with pytest.raises(DatasetValidationError) as exc:
        validator.validate_all()
    assert "Foreign key violation" in str(exc.value)


def test_quality_validation_fails_on_negative_monetary_value():
    """Verify validation fails fast when negative revenue is detected."""
    loader = get_data_loader()
    dfs = dict(loader.load_sheets())

    # Inject negative NET_REVENUE in Orders
    orders_df = dfs["Orders"].copy()
    orders_df.loc[0, "NET_REVENUE"] = -100.0
    dfs["Orders"] = orders_df

    validator = DataQualityValidator(dfs)
    with pytest.raises(DatasetValidationError) as exc:
        validator.validate_all()
    assert "Negative values detected" in str(exc.value)
