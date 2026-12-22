
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone
from contextlib import closing

DB_PATH = Path(__file__).resolve().parent / "invoices.db"


def get_connection():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def normalize(value):

    if not isinstance(value, str):
        return ""

    return " ".join(value.split()).casefold()


def init_db():

    with closing(get_connection()) as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT NOT NULL,
                invoice_number TEXT NOT NULL,
                normalized_vendor TEXT NOT NULL,
                normalized_invoice TEXT NOT NULL,
                invoice_date TEXT,
                currency TEXT,
                total TEXT NOT NULL,
                file_hash TEXT NOT NULL UNIQUE,
                invoice_data TEXT NOT NULL,
                status TEXT NOT NULL,
                approved_at TEXT NOT NULL,

                UNIQUE (
                    normalized_vendor,
                    normalized_invoice
                )
            )
        """)

        connection.commit()


def check_duplicate(data, file_hash):

    vendor = normalize(data.get("vendor_name"))

    invoice_number = normalize(
        data.get("invoice_number")
    )

    with closing(get_connection()) as connection:

        # Method 1: Exact document match
        existing = connection.execute("""
            SELECT * FROM invoices
            WHERE file_hash = ?
        """, (file_hash,)).fetchone()

        if existing:

            return {
                "is_duplicate": True,
                "reason": "Identical document already approved.",
                "existing_invoice": dict(existing)
            }

        # Method 2: Vendor and invoice number match
        if vendor and invoice_number:

            existing = connection.execute("""
                SELECT * FROM invoices
                WHERE normalized_vendor = ?
                AND normalized_invoice = ?
            """, (vendor, invoice_number)).fetchone()

            if existing:

                return {
                    "is_duplicate": True,
                    "reason": (
                        "An invoice with the same vendor "
                        "and invoice number already exists."
                    ),
                    "existing_invoice": dict(existing)
                }

    return {
        "is_duplicate": False,
        "reason": None,
        "existing_invoice": None
    }


def save_approved_invoice(data, file_hash):

    from validator import validate_invoice

    validation = validate_invoice(data)

    if validation["status"] != "VALIDATION_PASSED":

        return {
            "success": False,
            "message": "Invoice has unresolved validation issues."
        }

    duplicate = check_duplicate(data, file_hash)

    if duplicate["is_duplicate"]:

        return {
            "success": False,
            "message": duplicate["reason"]
        }

    try:

        with closing(get_connection()) as connection:

            connection.execute("""
                INSERT INTO invoices (
                    vendor_name,
                    invoice_number,
                    normalized_vendor,
                    normalized_invoice,
                    invoice_date,
                    currency,
                    total,
                    file_hash,
                    invoice_data,
                    status,
                    approved_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                data["vendor_name"],
                data["invoice_number"],
                normalize(data["vendor_name"]),
                normalize(data["invoice_number"]),
                data["invoice_date"],
                data["currency"],
                str(data["total"]),
                file_hash,
                json.dumps(data),
                "APPROVED",
                datetime.now(timezone.utc).isoformat()
            ))

            connection.commit()

        return {
            "success": True,
            "message": "Invoice approved and saved successfully."
        }

    except sqlite3.IntegrityError:

        return {
            "success": False,
            "message": "Duplicate invoice detected. Approval blocked."
        }


def get_invoice_history():

    with closing(get_connection()) as connection:

        records = connection.execute("""
            SELECT
                id,
                vendor_name,
                invoice_number,
                invoice_date,
                currency,
                total,
                status,
                approved_at
            FROM invoices
            ORDER BY id DESC
        """).fetchall()

        return [dict(record) for record in records]


if __name__ == "__main__":

    init_db()

    print("Invoice database initialized successfully.")
