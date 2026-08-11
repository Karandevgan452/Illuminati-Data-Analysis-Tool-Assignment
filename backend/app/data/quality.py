"""Data quality validator for startup dataset integrity checks."""

import pandas as pd
from app.core.errors import DatasetValidationError
from app.data.catalog import (
    EXPECTED_COLUMNS,
    FOREIGN_KEYS,
    NON_NEGATIVE_COLUMNS,
    PRIMARY_KEYS,
    REQUIRED_SHEETS,
)


class DataQualityValidator:
    """Performs validation checks on loaded dataset tables."""

    def __init__(self, dfs: dict[str, pd.DataFrame]):
        self.dfs = dfs
        self.errors: list[str] = []

    def validate_all(self) -> bool:
        """Runs all 10 startup validation checks. Raises DatasetValidationError if any fail."""
        self.errors = []

        self._check_required_sheets()
        self._check_required_columns()
        self._check_primary_keys()
        self._check_foreign_keys()
        self._check_date_coverage()
        self._check_non_negative_values()
        self._check_calendar_coverage()

        if self.errors:
            error_msg = "; ".join(self.errors)
            raise DatasetValidationError(f"Data quality validation failed: {error_msg}")

        return True

    def _check_required_sheets(self) -> None:
        missing = [s for s in REQUIRED_SHEETS if s not in self.dfs]
        if missing:
            self.errors.append(f"Missing required sheets: {missing}")

    def _check_required_columns(self) -> None:
        for sheet_name, expected_cols in EXPECTED_COLUMNS.items():
            if sheet_name in self.dfs:
                actual_cols = set(self.dfs[sheet_name].columns)
                missing_cols = [c for c in expected_cols if c not in actual_cols]
                if missing_cols:
                    self.errors.append(
                        f"Sheet '{sheet_name}' missing columns: {missing_cols}"
                    )

    def _check_primary_keys(self) -> None:
        for sheet_name, pk_col in PRIMARY_KEYS.items():
            if sheet_name in self.dfs and pk_col in self.dfs[sheet_name].columns:
                df = self.dfs[sheet_name]
                duplicates = df[df.duplicated(subset=[pk_col], keep=False)]
                if not duplicates.empty:
                    self.errors.append(
                        f"Duplicate primary key values in '{sheet_name}.{pk_col}': {duplicates[pk_col].unique().tolist()[:5]}"
                    )

    def _check_foreign_keys(self) -> None:
        for child_sheet, fk_col, parent_sheet, pk_col, allow_null in FOREIGN_KEYS:
            if (
                child_sheet in self.dfs
                and parent_sheet in self.dfs
                and fk_col in self.dfs[child_sheet].columns
                and pk_col in self.dfs[parent_sheet].columns
            ):
                child_vals = self.dfs[child_sheet][fk_col]
                if allow_null:
                    child_vals = child_vals.dropna()

                parent_pk_set = set(self.dfs[parent_sheet][pk_col].dropna().unique())
                invalid_fk = child_vals[~child_vals.isin(parent_pk_set)]

                if not invalid_fk.empty:
                    unresolved = invalid_fk.unique().tolist()[:5]
                    self.errors.append(
                        f"Foreign key violation: {child_sheet}.{fk_col} has values not in {parent_sheet}.{pk_col}: {unresolved}"
                    )

    def _check_date_coverage(self) -> None:
        if "Orders" in self.dfs and "ORDER_DATETIME" in self.dfs["Orders"].columns:
            orders_df = self.dfs["Orders"]
            max_date = orders_df["ORDER_DATETIME"].max()
            min_date = orders_df["ORDER_DATETIME"].min()

            if pd.isnull(max_date) or pd.isnull(min_date):
                self.errors.append("Orders dataset datetime values contain nulls or unparseable dates")
            else:
                max_date_str = max_date.strftime("%Y-%m-%d")
                if max_date_str != "2026-07-31":
                    self.errors.append(f"Expected max dataset date 2026-07-31, but got {max_date_str}")

    def _check_non_negative_values(self) -> None:
        for sheet_name, col_name in NON_NEGATIVE_COLUMNS:
            if sheet_name in self.dfs and col_name in self.dfs[sheet_name].columns:
                series = pd.to_numeric(self.dfs[sheet_name][col_name], errors="coerce")
                negatives = series[series < 0]
                if not negatives.empty:
                    self.errors.append(
                        f"Negative values detected in '{sheet_name}.{col_name}': {negatives.head().tolist()}"
                    )

    def _check_calendar_coverage(self) -> None:
        if (
            "Orders" in self.dfs
            and "Calendar" in self.dfs
            and "ORDER_DATE" in self.dfs["Orders"].columns
            and "DATE_STR" in self.dfs["Calendar"].columns
        ):
            order_dates = set(self.dfs["Orders"]["ORDER_DATE"].unique())
            calendar_dates = set(self.dfs["Calendar"]["DATE_STR"].unique())

            missing_dates = order_dates - calendar_dates
            if missing_dates:
                self.errors.append(
                    f"Order dates missing from Calendar dimension: {list(missing_dates)[:5]}"
                )


def validate_dataset(dfs: dict[str, pd.DataFrame]) -> bool:
    """Convenience function to validate loaded DataFrames."""
    validator = DataQualityValidator(dfs)
    return validator.validate_all()
