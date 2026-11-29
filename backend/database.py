import sqlite3
import os
from config import Config


def get_db():
    """Return a new SQLite connection."""
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables if they don't already exist."""
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    conn = get_db()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            username    TEXT    NOT NULL UNIQUE,
            email       TEXT    NOT NULL UNIQUE,
            password_hash TEXT  NOT NULL,
            role        TEXT    NOT NULL DEFAULT 'user',
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS products (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            name             TEXT    NOT NULL,
            category         TEXT    NOT NULL,
            sku              TEXT    UNIQUE,
            current_price    REAL    NOT NULL,
            cost_price       REAL    NOT NULL,
            min_price        REAL,
            max_price        REAL,
            inventory        INTEGER NOT NULL DEFAULT 0,
            description      TEXT,
            is_active        INTEGER NOT NULL DEFAULT 1,
            created_at       TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at       TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS sales_records (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id      INTEGER NOT NULL REFERENCES products(id),
            units_sold      INTEGER NOT NULL,
            sale_price      REAL    NOT NULL,
            revenue         REAL    NOT NULL,
            profit          REAL    NOT NULL,
            sale_date       TEXT    NOT NULL DEFAULT (date('now')),
            channel         TEXT    DEFAULT 'online',
            created_at      TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS competitor_prices (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id      INTEGER NOT NULL REFERENCES products(id),
            competitor_name TEXT    NOT NULL,
            price           REAL    NOT NULL,
            url             TEXT,
            recorded_at     TEXT    NOT NULL DEFAULT (datetime('now')),
            updated_at      TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS pricing_predictions (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id           INTEGER NOT NULL REFERENCES products(id),
            recommended_price    REAL    NOT NULL,
            expected_demand      REAL,
            expected_revenue     REAL,
            estimated_profit     REAL,
            price_adjustment_pct REAL,
            explanation          TEXT,
            applied              INTEGER NOT NULL DEFAULT 0,
            created_at           TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS price_history (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id  INTEGER NOT NULL REFERENCES products(id),
            old_price   REAL    NOT NULL,
            new_price   REAL    NOT NULL,
            reason      TEXT,
            changed_by  INTEGER REFERENCES users(id),
            changed_at  TEXT    NOT NULL DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS reports (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT    NOT NULL,
            report_type TEXT    NOT NULL,
            parameters  TEXT,
            file_path   TEXT,
            status      TEXT    NOT NULL DEFAULT 'pending',
            created_by  INTEGER REFERENCES users(id),
            created_at  TEXT    NOT NULL DEFAULT (datetime('now')),
            completed_at TEXT
        );
    """)

    conn.commit()
    conn.close()
