from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "labpulse.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
CSV_PATH = BASE_DIR / "data" / "lab_samples_2026.csv"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_and_load_db() -> Path:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    df = pd.read_csv(CSV_PATH)
    with get_connection() as conn:
        conn.executescript(schema_sql)
        df.to_sql("lab_samples", conn, if_exists="replace", index=False)
        conn.commit()
    return DB_PATH


if __name__ == "__main__":
    p = init_and_load_db()
    print("Database ready at:", p)
