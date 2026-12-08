import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "student_db"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        row_factory=dict_row,
    )


def run_query(sql: str) -> list[dict]:
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            if cur.description is None:
                return []
            return cur.fetchall()


def get_schema_summary() -> str:
    sql = """
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = 'public'
        ORDER BY table_name, ordinal_position;
    """
    rows = run_query(sql)
    tables: dict[str, list[str]] = {}
    for row in rows:
        tables.setdefault(row["table_name"], []).append(
            f"{row['column_name']} ({row['data_type']})"
        )
    return "\n".join(
        f"Table {tbl}: {', '.join(cols)}" for tbl, cols in tables.items()
    )


if __name__ == "__main__":
    print("--- Database Schema ---")
    print(get_schema_summary())

    print("\n--- Test Query: Top 5 Students by Total Marks ---")
    results = run_query("""
        SELECT s.name, SUM(e.marks) AS total_marks
        FROM students s
        JOIN enrollments e ON s.student_id = e.student_id
        GROUP BY s.student_id, s.name
        ORDER BY total_marks DESC
        LIMIT 5;
    """)
    for row in results:
        print(row)
