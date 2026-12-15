"""Reproduce the seven case studies using only the Python standard library."""
import csv
from pathlib import Path
import sqlite3

import build_portfolio
import evaluate_no_show

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"


def load_snapshots(db):
    for table, columns, expected in [
        ("metro", "market TEXT, as_of TEXT, year TEXT, value REAL, growth REAL, snapshot TEXT, kind TEXT", 275),
        ("campus", 'month TEXT, month_no TEXT, "group" TEXT, quarter TEXT, records INTEGER, minutes REAL, unmapped INTEGER', 72),
    ]:
        with (ROOT / f"{table}.csv").open(encoding="utf-8", newline="") as f:
            reader = csv.reader(f)
            header = next(reader)
            rows = [[field or None for field in row] for row in reader]
        assert len(rows) == expected
        db.execute(f"CREATE TABLE {table} ({columns})")
        assert header == [c[1] for c in db.execute(f"PRAGMA table_info({table})")]
        db.executemany(f"INSERT INTO {table} VALUES (?,?,?,?,?,?,?)", rows)


def main():
    build_portfolio.main()
    evaluate_no_show.main()
    with sqlite3.connect(OUT / "career_portfolio.sqlite") as db:
        load_snapshots(db)
        assert db.execute("SELECT SUM(records), ROUND(100.0*SUM(unmapped)/SUM(records),1) FROM campus").fetchone() == (2513790, 78.6)
        for query in sorted(ROOT.glob("0?_*.sql")):
            result = db.execute(query.read_text(encoding="utf-8-sig"))
            rows = result.fetchall()
            assert rows
            if query.name.startswith("06"):
                assert len(rows) == 10 and rows[0][0] == "Boston, MA"
            if query.name.startswith("01"):
                assert rows[0][4:6] == (-6.0, 15)
            with (OUT / query.with_suffix(".csv").name).open("w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow([col[0] for col in result.description])
                writer.writerows(rows)
            print(query.stem, len(rows), "rows")


if __name__ == "__main__":
    main()
