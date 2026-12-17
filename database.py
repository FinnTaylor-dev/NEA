import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("data/nutritracker.db")


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialise_database():
    with get_connection() as connect:
        connect.execute("""
                    CREATE TABLE IF NOT EXISTS food_entries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        eaten_at TEXT NOT NULL,
                        meal TEXT NOT NULL,
                        food_name TEXT NOT NULL,
                        amount REAL NOT NULL,
                        unit TEXT NOT NULL,
                        calories REAL NOT NULL,
                        protein_g REAL NOT NULL DEFAULT 0,
                        fat_g REAL NOT NULL DEFAULT 0,
                        carbs_g REAL NOT NULL DEFAULT 0
                    )
                """)


def add_food_entry(
    food_name,
    amount,
    unit,
    calories,
    protein_g=0,
    fat_g=0,
    carbs_g=0,
    meal="Unspecified",
    eaten_at=None,
):
    if eaten_at is None:
        eaten_at = datetime.now().isoformat(timespec="minutes")

    with get_connection() as conn:
        cursor = conn.execute(
            """
                INSERT INTO food_entries (
                    eaten_at, meal, food_name, amount, unit,
                    calories, protein_g, fat_g, carbs_g
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                eaten_at,
                meal,
                food_name,
                amount,
                unit,
                calories,
                protein_g,
                fat_g,
                carbs_g,
            ),
        )
        return cursor.lastrowid


def get_entries_for_day(day):
    # day should be in the format YYYY-MM-DD
    with get_connection() as connect:
        return connect.execute(
            """
                    SELECT id, eaten_at, meal, food_name, amount, unit,
                           calories, protein_g, fat_g, carbs_g
                    FROM food_entries
                    WHERE date(eaten_at) = ?
                    ORDER BY eaten_at
                """,
            (day,),
        ).fetchall()


def get_daily_totals(day):
    with get_connection() as conn:
        return conn.execute(
            """
            SELECT
                COALESCE(SUM(calories), 0),
                COALESCE(SUM(protein_g), 0),
                COALESCE(SUM(fat_g), 0),
                COALESCE(SUM(carbs_g), 0)
            FROM food_entries
            WHERE date(eaten_at) = ?
        """,
            (day,),
        ).fetchone()


def delete_food_entry(entry_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM food_entries WHERE id = ?", (entry_id,))
