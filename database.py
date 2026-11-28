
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

        # Emergency contacts table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS emergency_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL UNIQUE,
                relationship TEXT,
                created_at TEXT NOT NULL
            )
        """)

        # Location history table
        conn.execute("""
            CREATE TABLE IF NOT EXISTS location_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                emergency_id INTEGER,
                journey_id INTEGER,
                latitude REAL NOT NULL,
                longitude REAL NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (emergency_id) REFERENCES emergencies(id),
                FOREIGN KEY (journey_id) REFERENCES journeys(id)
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


# --------------------------------
# SAVE LOCATION
# --------------------------------

def save_location(
    emergency_id,
    journey_id,
    latitude,
    longitude,
    created_at
):

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO location_history (
                emergency_id,
                journey_id,
                latitude,
                longitude,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            emergency_id,
            journey_id,
            latitude,
            longitude,
            created_at
        ))

        conn.commit()

        return cursor.lastrowid


# --------------------------------
# GET LOCATION HISTORY
# --------------------------------

def get_location_history(journey_id=None, emergency_id=None):

    with get_connection() as conn:

        if journey_id is not None:
            rows = conn.execute("""
                SELECT * FROM location_history
                WHERE journey_id = ?
                ORDER BY id DESC
            """, (journey_id,)).fetchall()

        elif emergency_id is not None:
            rows = conn.execute("""
                SELECT * FROM location_history
                WHERE emergency_id = ?
                ORDER BY id DESC
            """, (emergency_id,)).fetchall()

        else:
            return []

        return [dict(row) for row in rows]


# --------------------------------
# ADD EMERGENCY CONTACT
# --------------------------------

def add_emergency_contact(name, phone, relationship, created_at):

    with get_connection() as conn:

        cursor = conn.execute("""
            INSERT INTO emergency_contacts (
                name, phone, relationship, created_at
            )
            VALUES (?, ?, ?, ?)
        """, (name, phone, relationship, created_at))

        conn.commit()

        return cursor.lastrowid


# --------------------------------
# GET EMERGENCY CONTACTS
# --------------------------------

def get_emergency_contacts():

    with get_connection() as conn:

        rows = conn.execute("""
            SELECT * FROM emergency_contacts
            ORDER BY id DESC
        """).fetchall()

        return [dict(row) for row in rows]


# --------------------------------
# DELETE EMERGENCY CONTACT
# --------------------------------

def delete_emergency_contact(contact_id):

    with get_connection() as conn:

        cursor = conn.execute("""
            DELETE FROM emergency_contacts
            WHERE id = ?
        """, (contact_id,))

        conn.commit()

        return cursor.rowcount > 0
