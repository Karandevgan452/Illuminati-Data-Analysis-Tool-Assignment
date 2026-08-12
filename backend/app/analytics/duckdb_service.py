"""DuckDB database analytics service providing query execution and parameter binding."""

from typing import Any
import duckdb
import pandas as pd
import structlog
from app.core.errors import ToolExecutionError
from app.data.loader import get_data_loader

logger = structlog.get_logger(__name__)


class DuckDBService:
    """Analytics service managing DuckDB connection and safe query execution."""

    def __init__(self, conn: duckdb.DuckDBPyConnection | None = None):
        if conn is None:
            loader = get_data_loader()
            self.conn = loader.register_in_duckdb()
        else:
            self.conn = conn

    def query_df(self, sql: str, params: list[Any] | dict[str, Any] | None = None) -> pd.DataFrame:
        """Executes a SQL SELECT query with parameters and returns a Pandas DataFrame."""
        try:
            if params:
                df = self.conn.execute(sql, params).df()
            else:
                df = self.conn.execute(sql).df()
            logger.info("duckdb.query_executed", row_count=len(df))
            return df
        except Exception as e:
            logger.error("duckdb.query_failed", error=str(e), sql=sql)
            raise ToolExecutionError(f"DuckDB query execution failed: {e}", details={"sql": sql})

    def query_one(self, sql: str, params: list[Any] | dict[str, Any] | None = None) -> tuple | None:
        """Executes a query and returns the first row tuple or None."""
        try:
            if params:
                res = self.conn.execute(sql, params).fetchone()
            else:
                res = self.conn.execute(sql).fetchone()
            logger.info("duckdb.fetchone_executed", found=res is not None)
            return res
        except Exception as e:
            logger.error("duckdb.fetchone_failed", error=str(e), sql=sql)
            raise ToolExecutionError(f"DuckDB fetchone query failed: {e}", details={"sql": sql})

    def query_dicts(self, sql: str, params: list[Any] | dict[str, Any] | None = None) -> list[dict[str, Any]]:
        """Executes a query and returns results as a list of dictionaries."""
        df = self.query_df(sql, params)
        return df.to_dict(orient="records")


# Global singleton instance for app analytics
_duckdb_service_instance: DuckDBService | None = None


def get_duckdb_service(conn: duckdb.DuckDBPyConnection | None = None) -> DuckDBService:
    """Returns singleton instance of DuckDBService."""
    global _duckdb_service_instance
    if _duckdb_service_instance is None or conn is not None:
        _duckdb_service_instance = DuckDBService(conn)
    return _duckdb_service_instance
