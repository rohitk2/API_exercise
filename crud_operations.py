import json
import sqlite3
from typing import Optional

DB_PATH = "sample_data.db"
TABLE_NAME = "sample_data"


def _get_connection():
    """Return a connection to the SQLite database."""
    return sqlite3.connect(DB_PATH)


def _connection_row_factory(conn):
    """Configure connection to return rows as dictionaries."""
    conn.row_factory = sqlite3.Row
    return conn


def create(name: str, age: int, city: str, occupation: str, salary: int,
           years_experience: int, satisfaction_score: float) -> int:
    """Insert a new record. Returns the id of the inserted row."""
    conn = _get_connection()
    try:
        cursor = conn.execute(
            """
            INSERT INTO sample_data (name, age, city, occupation, salary, years_experience, satisfaction_score)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (name, age, city, occupation, salary, years_experience, satisfaction_score),
        )
        new_id = cursor.lastrowid
        cursor.execute("UPDATE sample_data SET id = ? WHERE rowid = ?", (new_id, new_id))
        conn.commit()
        return new_id
    finally:
        conn.close()


def read_(num_records: int = None) -> list[dict]:
    """Return all records as a list of dictionaries."""
    conn = _connection_row_factory(_get_connection())
    try:
        rows = conn.execute("SELECT * FROM sample_data LIMIT ?", (num_records,)).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


ALLOWED_COLUMNS = frozenset(("name", "age", "city", "occupation", "salary", "years_experience", "satisfaction_score"))


def read_by_filter(**filters) -> list[dict]:
    """Return records matching all given filters. Use any subset of allowed columns as keyword args."""
    filters = {k: v for k, v in filters.items() if k in ALLOWED_COLUMNS and v is not None}
    conn = _connection_row_factory(_get_connection())
    try:
        if not filters:
            rows = conn.execute("SELECT * FROM sample_data").fetchall()
        else:
            where = " AND ".join(f"{k} = ?" for k in filters.keys())
            values = tuple(filters.values())
            rows = conn.execute(f"SELECT * FROM sample_data WHERE {where}", values).fetchall()
        return [dict(row) for row in rows]
    finally:
        conn.close()


def read_by_id(id: int) -> Optional[dict]:
    """Return a single record by id, or None if not found."""
    conn = _connection_row_factory(_get_connection())
    try:
        row = conn.execute("SELECT * FROM sample_data WHERE id = ?", (id,)).fetchone()
        return dict(row) if row else None
    finally:
        conn.close()


def update(id: int, **kwargs) -> bool:
    """Update a record by id. Returns True if a row was updated, False otherwise.
    Pass only the columns you want to update, e.g. update(1, salary=130000, city='Boston').
    """
    if not kwargs:
        return False
    kwargs = {k: v for k, v in kwargs.items() if k in ALLOWED_COLUMNS}
    if not kwargs:
        return False
    columns = ", ".join(f"{k} = ?" for k in kwargs.keys())
    values = list(kwargs.values()) + [id]
    conn = _get_connection()
    try:
        cursor = conn.execute(
            f"UPDATE sample_data SET {columns} WHERE id = ?",
            values,
        )
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def delete(id: int) -> bool:
    """Delete a record by id. Returns True if a row was deleted, False otherwise."""
    conn = _get_connection()
    try:
        cursor = conn.execute("DELETE FROM sample_data WHERE id = ?", (id,))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()

if __name__ == "__main__":
    print(json.dumps(read_(num_records=3), indent=2, default=str))
    deleted = delete(3)
    print(deleted)
    updated = update(2, salary=120000, city='New York')
    inserted = create(name='SWAGGGGGG', age=69, city='Bitcoin City', occupation='Tools Engineer', salary=90000000, years_experience=1000, satisfaction_score=-3)
    print(inserted)
    print(json.dumps(read_by_id(inserted), indent=2, default=str))