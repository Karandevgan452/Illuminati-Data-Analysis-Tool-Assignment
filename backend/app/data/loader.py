"""Excel dataset loader and DuckDB table registration manager."""

from pathlib import Path
import pandas as pd
import duckdb
from app.core.config import settings
from app.core.errors import DatasetValidationError
from app.data.catalog import REQUIRED_SHEETS


class DataLoader:
    """Loads QuickBite dataset sheets into Pandas DataFrames and DuckDB tables."""

    def __init__(self, file_path: str | Path | None = None):
        self.file_path = Path(file_path) if file_path else settings.dataset_absolute_path
        self._dfs: dict[str, pd.DataFrame] = {}
        self._db_conn: duckdb.DuckDBPyConnection | None = None

    def load_sheets(self, force_reload: bool = False) -> dict[str, pd.DataFrame]:
        """Loads and parses all required sheets from Excel workbook."""
        if self._dfs and not force_reload:
            return self._dfs

        if not self.file_path.exists():
            raise DatasetValidationError(f"Dataset file not found at path: {self.file_path}")

        try:
            excel_file = pd.ExcelFile(self.file_path)
        except Exception as e:
            raise DatasetValidationError(f"Failed to open Excel workbook: {e}")

        # Check required sheets
        missing_sheets = [s for s in REQUIRED_SHEETS if s not in excel_file.sheet_names]
        if missing_sheets:
            raise DatasetValidationError(
                f"Missing required sheets in dataset: {missing_sheets}"
            )

        dfs: dict[str, pd.DataFrame] = {}
        for sheet_name in REQUIRED_SHEETS:
            df = pd.read_excel(excel_file, sheet_name=sheet_name)
            dfs[sheet_name] = df

        # Parse DateTime fields safely
        if "Orders" in dfs and "ORDER_DATETIME" in dfs["Orders"].columns:
            dfs["Orders"]["ORDER_DATETIME"] = pd.to_datetime(dfs["Orders"]["ORDER_DATETIME"])
            dfs["Orders"]["ORDER_DATE"] = dfs["Orders"]["ORDER_DATETIME"].dt.strftime("%Y-%m-%d")

        if "Calendar" in dfs and "DATE" in dfs["Calendar"].columns:
            dfs["Calendar"]["DATE"] = pd.to_datetime(dfs["Calendar"]["DATE"])
            dfs["Calendar"]["DATE_STR"] = dfs["Calendar"]["DATE"].dt.strftime("%Y-%m-%d")

        if "Customer_Master" in dfs and "JOIN_DATE" in dfs["Customer_Master"].columns:
            dfs["Customer_Master"]["JOIN_DATE"] = pd.to_datetime(dfs["Customer_Master"]["JOIN_DATE"])

        if "Promotions" in dfs:
            for col in ["START_DATE", "END_DATE"]:
                if col in dfs["Promotions"].columns:
                    dfs["Promotions"][col] = pd.to_datetime(dfs["Promotions"][col])

        if "Store_Master" in dfs and "OPENING_DATE" in dfs["Store_Master"].columns:
            dfs["Store_Master"]["OPENING_DATE"] = pd.to_datetime(dfs["Store_Master"]["OPENING_DATE"])

        self._dfs = dfs
        return self._dfs

    def register_in_duckdb(
        self, conn: duckdb.DuckDBPyConnection | None = None
    ) -> duckdb.DuckDBPyConnection:
        """Registers loaded DataFrames as virtual DuckDB tables."""
        if not self._dfs:
            self.load_sheets()

        if conn is None:
            conn = duckdb.connect(database=":memory:")

        for sheet_name, df in self._dfs.items():
            # Sanitize table name for SQL
            table_name = sheet_name.replace(" ", "_").replace("-", "_")
            conn.register(table_name, df)

        self._db_conn = conn
        return conn

    @property
    def dataframes(self) -> dict[str, pd.DataFrame]:
        if not self._dfs:
            self.load_sheets()
        return self._dfs


# Global singleton instance for app-wide sharing
_data_loader_instance: DataLoader | None = None


def get_data_loader(file_path: str | Path | None = None) -> DataLoader:
    """Returns singleton instance of DataLoader."""
    global _data_loader_instance
    if _data_loader_instance is None or file_path is not None:
        _data_loader_instance = DataLoader(file_path)
    return _data_loader_instance
