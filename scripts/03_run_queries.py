"""Run every question in sql/ and save the answers.

Run from any folder: python scripts/03_run_queries.py
Results: one CSV per question in outputs/tables/, and all of them in outputs/olist_analysis.xlsx.
"""

from pathlib import Path

import duckdb
import pandas as pd

PROJECT = Path(__file__).resolve().parent.parent
DB_PATH = PROJECT / "data" / "olist.duckdb"
SQL_DIR = PROJECT / "sql"
TABLES_DIR = PROJECT / "outputs" / "tables"
EXCEL_PATH = PROJECT / "outputs" / "olist_analysis.xlsx"


def run_queries() -> dict[str, pd.DataFrame]:
    """Run each .sql file in order, and return the answers by file name."""
    if not DB_PATH.exists():
        raise FileNotFoundError(f"{DB_PATH} is missing. Run: python scripts/load_duckdb.py")
    files = sorted(SQL_DIR.glob("*.sql"))
    if not files:
        raise FileNotFoundError(f"No .sql files in {SQL_DIR}")

    answers = {}
    with duckdb.connect(str(DB_PATH), read_only=True) as con:
        for file in files:
            answers[file.stem] = con.execute(file.read_text(encoding="utf-8")).df()
    return answers


def save_answers(answers: dict[str, pd.DataFrame]) -> None:
    """Save each answer as a CSV, and all answers as sheets of one Excel file."""
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    with pd.ExcelWriter(EXCEL_PATH, engine="openpyxl") as writer:
        for name, answer in answers.items():
            answer.to_csv(TABLES_DIR / f"{name}.csv", index=False)
            answer.to_excel(writer, sheet_name=name, index=False)

            sheet = writer.sheets[name]
            sheet.freeze_panes = "A2"
            for column in sheet.columns:
                longest = max(len(str(cell.value)) for cell in column)
                sheet.column_dimensions[column[0].column_letter].width = min(longest + 2, 30)
                for cell in column:
                    if cell.is_date:
                        cell.number_format = "YYYY-MM"   # months, without day and time


if __name__ == "__main__":
    answers = run_queries()
    for name, answer in answers.items():
        print(f"\n{name} ({len(answer)} rows)")
        print(answer.to_string(index=False))
    save_answers(answers)
    print(f"\nSaved {len(answers)} CSV files to {TABLES_DIR.relative_to(PROJECT)}")
    print(f"Saved {len(answers)} sheets to {EXCEL_PATH.relative_to(PROJECT)}")
