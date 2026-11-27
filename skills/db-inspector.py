"""
db-inspector.py — MCP tool to inspect database schemas.

Usage:
  Run directly:  python db-inspector.py
  Or register in claude.json as an MCP server.

Requires:
  pip install fastmcp sqlalchemy
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

from fastmcp import FastMCP

# ---------------------------------------------------------------------------
# MCP Server Initialization
# ---------------------------------------------------------------------------

mcp = FastMCP(
    name="db-inspector",
    description="Inspect database schemas and run read-only queries.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------


@mcp.tool()
def list_tables(database_url: str) -> list[str]:
    """List all tables in the given database.

    Args:
        database_url: SQLAlchemy-compatible database URL
            (e.g. sqlite:///path/to/db.sqlite3).

    Returns:
        List of table names.
    """
    from sqlalchemy import create_engine, inspect

    engine = create_engine(database_url)
    inspector = inspect(engine)
    return inspector.get_table_names()


@mcp.tool()
def describe_table(database_url: str, table_name: str) -> list[dict]:
    """Describe the columns of a specific table.

    Args:
        database_url: SQLAlchemy-compatible database URL.
        table_name: Name of the table to inspect.

    Returns:
        List of column info dicts with keys: name, type, nullable, default.
    """
    from sqlalchemy import create_engine, inspect

    engine = create_engine(database_url)
    inspector = inspect(engine)
    columns = inspector.get_columns(table_name)
    return [
        {
            "name": col["name"],
            "type": str(col["type"]),
            "nullable": col.get("nullable", True),
            "default": str(col.get("default", "")),
        }
        for col in columns
    ]


# ---------------------------------------------------------------------------
# CLI Entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    database_url = os.environ.get("DATABASE_URL")
    if not database_url:
        print(
            "❌ Set DATABASE_URL environment variable before running.",
            file=sys.stderr,
        )
        sys.exit(1)

    print(f"🔌 Connecting to: {database_url}")
    tables = list_tables(database_url)
    print(f"📋 Found {len(tables)} table(s):")
    for table in tables:
        print(f"\n  ├─ {table}")
        for col in describe_table(database_url, table):
            print(f"  │  ├─ {col['name']:20s} {col['type']:20s}")

    mcp.run(transport="stdio")
