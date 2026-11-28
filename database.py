
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "safeher.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS emergencies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reason TEXT NOT NULL,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                notification_status TEXT NOT NULL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS journeys (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                destination TEXT NOT NULL,
                deadline TEXT NOT NULL,
                created_at TEXT NOT NULL,
                status TEXT NOT NULL,
                latitude REAL,
                longitude REAL
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS notification_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                emergency_id INTEGER,
                journey_id INTEGER,
                recipient TEXT NOT NULL,
                message TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        conn.commit()


def create_emergency(
    reason,
    latitude,
    longitude,
    created_at,
    status,
    notification_status
):

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO emergencies (
                reason,
                latitude,
                longitude,
                created_at,
                status,
                notification_status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            reason,
            latitude,
            longitude,
            created_at,
            status,
            notification_status
        ))

        conn.commit()

        return cursor.lastrowid


def get_emergency(emergency_id):

    with get_connection() as conn:

        row = conn.execute("""
            SELECT * FROM emergencies
            WHERE id = ?
        """, (emergency_id,)).fetchone()

        return dict(row) if row else None


def create_journey(
    destination,
    deadline,
    created_at,
    latitude=None,
    longitude=None
):

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO journeys (
                destination,
                deadline,
                created_at,
                status,
                latitude,
                longitude
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            destination,
            deadline,
            created_at,
            "active",
            latitude,
            longitude
        ))

        conn.commit()

        return cursor.lastrowid


def get_journey(journey_id):

    with get_connection() as conn:

        row = conn.execute("""
            SELECT * FROM journeys
            WHERE id = ?
        """, (journey_id,)).fetchone()

        return dict(row) if row else None


def get_active_journeys():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT * FROM journeys
            WHERE status = 'active'
        """).fetchall()

        return [dict(row) for row in rows]


def update_journey_status(journey_id, status):

    with get_connection() as conn:

        conn.execute("""
            UPDATE journeys
            SET status = ?
            WHERE id = ? AND status = 'active'
        """, (status, journey_id))

        conn.commit()


def log_notification(
    emergency_id,
    journey_id,
    recipient,
    message,
    status,
    created_at
):

    with get_connection() as conn:

        conn.execute("""
            INSERT INTO notification_logs (
                emergency_id,
                journey_id,
                recipient,
                message,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            emergency_id,
            journey_id,
            recipient,
            message,
            status,
            created_at
        ))

        conn.commit()
