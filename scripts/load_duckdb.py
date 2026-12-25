"""Save the clean tables from data_prep.py to data/olist.duckdb.

Run from the project root: python scripts/load_duckdb.py
The database is rebuilt from the CSV files on every run.
"""

import duckdb

from data_prep import DATA_DIR, log, require, tables

DB_PATH = DATA_DIR / "olist.duckdb"
TEMP_PATH = DATA_DIR / "olist_new.duckdb"


def load_tables() -> None:
    """Write every table to a new database file, and check it against the original."""
    TEMP_PATH.unlink(missing_ok=True)
    with duckdb.connect(str(TEMP_PATH)) as con:
        for name, table in tables.items():
            con.register("source", table)
            con.execute(f'CREATE TABLE "{name}" AS SELECT * FROM source')
            con.unregister("source")

            # count(column) skips missing values, so this compares rows and missing values
            counts = ", ".join(f'count("{col}")' for col in table.columns)
            saved = con.execute(f'SELECT count(*), {counts} FROM "{name}"').fetchall()[0]
            expected = (len(table), *(int(n) for n in table.notna().sum()))
            require(saved == expected, f"{name}: the saved table does not match the original")
            log.info("saved %-21s %9s rows", name, f"{len(table):,}")

    # Replace the old database only after every table was saved and checked
    TEMP_PATH.replace(DB_PATH)
    log.info("database ready: %s", DB_PATH)


if __name__ == "__main__":
    load_tables()
