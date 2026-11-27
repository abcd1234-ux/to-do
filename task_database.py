import hashlib
import hmac
import secrets
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator
from uuid import uuid4


DATABASE_PATH = Path(__file__).resolve().with_name("tasks.db")
PASSWORD_ITERATIONS = 310_000


@contextmanager
def _connect(database_path: Path = DATABASE_PATH) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(database_path, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database(database_path: Path = DATABASE_PATH) -> None:
    with _connect(database_path) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                password_salt BLOB NOT NULL,
                password_hash BLOB NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                text TEXT NOT NULL CHECK (length(text) BETWEEN 1 AND 200),
                done INTEGER NOT NULL DEFAULT 0 CHECK (done IN (0, 1)),
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            );

            CREATE INDEX IF NOT EXISTS tasks_user_created
            ON tasks(user_id, created_at DESC);
            """
        )


def _hash_password(password: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ITERATIONS,
    )


def create_account(
    email: str,
    password: str,
    database_path: Path = DATABASE_PATH,
) -> int | None:
    normalized_email = email.strip().lower()
    salt = secrets.token_bytes(16)
    password_hash = _hash_password(password, salt)

    with _connect(database_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO users (email, password_salt, password_hash)
            VALUES (?, ?, ?)
            ON CONFLICT(email) DO NOTHING
            """,
            (normalized_email, salt, password_hash),
        )
        if cursor.rowcount == 0:
            return None
        return cursor.lastrowid


def authenticate_user(
    email: str,
    password: str,
    database_path: Path = DATABASE_PATH,
) -> dict[str, int | str] | None:
    with _connect(database_path) as connection:
        user = connection.execute(
            "SELECT id, email, password_salt, password_hash FROM users WHERE email = ?",
            (email.strip().lower(),),
        ).fetchone()

    if user is None:
        return None

    password_hash = _hash_password(password, user["password_salt"])
    if not hmac.compare_digest(password_hash, user["password_hash"]):
        return None

    return {"id": user["id"], "email": user["email"]}


def get_tasks(user_id: int, database_path: Path = DATABASE_PATH) -> list[dict[str, object]]:
    with _connect(database_path) as connection:
        rows = connection.execute(
            """
            SELECT id, text, done
            FROM tasks
            WHERE user_id = ?
            ORDER BY created_at DESC, rowid DESC
            """,
            (user_id,),
        ).fetchall()
    return [{"id": row["id"], "text": row["text"], "done": bool(row["done"])} for row in rows]


def add_task(user_id: int, text: str, database_path: Path = DATABASE_PATH) -> None:
    with _connect(database_path) as connection:
        connection.execute(
            "INSERT INTO tasks (id, user_id, text) VALUES (?, ?, ?)",
            (uuid4().hex, user_id, text.strip()),
        )


def set_task_completed(
    user_id: int,
    task_id: str,
    completed: bool,
    database_path: Path = DATABASE_PATH,
) -> bool:
    with _connect(database_path) as connection:
        cursor = connection.execute(
            "UPDATE tasks SET done = ? WHERE id = ? AND user_id = ?",
            (completed, task_id, user_id),
        )
        return cursor.rowcount == 1


def delete_task(user_id: int, task_id: str, database_path: Path = DATABASE_PATH) -> bool:
    with _connect(database_path) as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, user_id),
        )
        return cursor.rowcount == 1
