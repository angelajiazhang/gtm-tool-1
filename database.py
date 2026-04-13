"""
SQLite database layer for the Applied Compute GTM tool.
Handles all reads, writes, and schema initialization.
"""

import sqlite3
import pandas as pd
from datetime import datetime
from companies import F500_TARGETS

DB_PATH = "gtm.db"

ALLOWED_PIPELINE_FIELDS = {
    "status", "priority", "use_case", "target_team", "target_persona",
    "why_now", "notes", "last_research_date", "last_touch_date",
    "next_action", "next_touch_type", "updated_date",
}


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS companies (
            id       INTEGER PRIMARY KEY AUTOINCREMENT,
            name     TEXT NOT NULL,
            industry TEXT,
            hq       TEXT,
            website  TEXT,
            added_date TEXT DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS pipeline (
            id                 INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id         INTEGER UNIQUE,
            status             TEXT DEFAULT 'identified',
            priority           INTEGER DEFAULT 3,
            use_case           TEXT,
            target_team        TEXT,
            target_persona     TEXT,
            why_now            TEXT,
            notes              TEXT,
            last_research_date TEXT,
            last_touch_date    TEXT,
            next_action        TEXT,
            next_touch_type    TEXT,
            updated_date       TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        );

        CREATE TABLE IF NOT EXISTS drafts (
            id                   INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id           INTEGER,
            email_subject        TEXT,
            email_body           TEXT,
            persona              TEXT,
            next_touch           TEXT,
            next_touch_rationale TEXT,
            status               TEXT DEFAULT 'pending_review',
            created_date         TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        );

        CREATE TABLE IF NOT EXISTS contacts (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            name       TEXT,
            title      TEXT,
            linkedin   TEXT,
            email      TEXT,
            notes      TEXT,
            added_date TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        );

        CREATE TABLE IF NOT EXISTS activity_log (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            action     TEXT,
            details    TEXT,
            date       TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        );
    """)
    conn.commit()
    conn.close()


def migrate_db():
    """Ensure all tables exist — safe to run on any existing database."""
    conn = get_conn()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS signals (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER,
            title      TEXT,
            content    TEXT,
            source     TEXT,
            date       TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (company_id) REFERENCES companies(id)
        )
    """)
    conn.commit()
    conn.close()


def seed_companies():
    """Populate companies and pipeline tables from F500_TARGETS on first run."""
    conn = get_conn()
    c = conn.cursor()

    count = c.execute("SELECT COUNT(*) FROM companies").fetchone()[0]
    if count > 0:
        conn.close()
        return

    for company in F500_TARGETS:
        c.execute(
            "INSERT INTO companies (name, industry, hq, website) VALUES (?, ?, ?, ?)",
            (company["name"], company["industry"], company["hq"], company["website"]),
        )
        company_id = c.lastrowid
        c.execute(
            "INSERT INTO pipeline (company_id, status, priority) VALUES (?, 'identified', 3)",
            (company_id,),
        )

    conn.commit()
    conn.close()


# ── Read ──────────────────────────────────────────────────────────────────────

def get_all_companies() -> pd.DataFrame:
    conn = get_conn()
    df = pd.read_sql_query(
        """
        SELECT
            c.id, c.name, c.industry, c.hq, c.website,
            COALESCE(p.status, 'identified')  AS status,
            COALESCE(p.priority, 3)           AS priority,
            p.use_case, p.target_persona,
            p.last_touch_date, p.next_action, p.notes
        FROM companies c
        LEFT JOIN pipeline p ON c.id = p.company_id
        ORDER BY p.priority DESC NULLS LAST, c.name ASC
        """,
        conn,
    )
    conn.close()
    df["priority"] = df["priority"].fillna(3).astype(int)
    return df


def get_company_detail(company_id: int) -> dict:
    conn = get_conn()
    row = conn.execute(
        """
        SELECT
            c.id, c.name, c.industry, c.hq, c.website, c.added_date,
            p.status, p.priority, p.use_case, p.target_team, p.target_persona,
            p.why_now, p.notes, p.last_touch_date, p.next_action,
            p.next_touch_type, p.last_research_date
        FROM companies c
        LEFT JOIN pipeline p ON c.id = p.company_id
        WHERE c.id = ?
        """,
        (company_id,),
    ).fetchone()
    conn.close()
    if not row:
        return {}
    return dict(row)


def get_drafts(status: str = "pending_review") -> list:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT d.id, d.company_id, c.name AS company_name,
               d.email_subject, d.email_body, d.persona,
               d.next_touch, d.next_touch_rationale, d.status, d.created_date
        FROM drafts d
        JOIN companies c ON d.company_id = c.id
        WHERE d.status = ?
        ORDER BY d.created_date DESC
        """,
        (status,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_company_drafts(company_id: int) -> list:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT id, email_subject, email_body, persona,
               next_touch, next_touch_rationale, status, created_date
        FROM drafts
        WHERE company_id = ?
        ORDER BY created_date DESC
        """,
        (company_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_company_signals(company_id: int) -> list:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT title, content, source, date
        FROM signals
        WHERE company_id = ?
        ORDER BY date DESC
        LIMIT 15
        """,
        (company_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def save_signals(company_id: int, sources: list):
    """Store research sources (article URLs + snippets) as signals. Replaces prior signals."""
    if not sources:
        return
    conn = get_conn()
    c = conn.cursor()
    c.execute("DELETE FROM signals WHERE company_id = ?", (company_id,))
    for src in sources:
        c.execute(
            "INSERT INTO signals (company_id, title, content, source) VALUES (?, ?, ?, ?)",
            (
                company_id,
                src.get("title", ""),
                src.get("snippet", ""),
                src.get("url", ""),
            ),
        )
    conn.commit()
    conn.close()


def get_company_activity(company_id: int) -> list:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT action, details, date
        FROM activity_log
        WHERE company_id = ?
        ORDER BY date DESC
        LIMIT 30
        """,
        (company_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_contacts(company_id: int) -> list:
    conn = get_conn()
    rows = conn.execute(
        """
        SELECT name, title, email, linkedin, notes, added_date
        FROM contacts
        WHERE company_id = ?
        ORDER BY added_date DESC
        """,
        (company_id,),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]


# ── Write ─────────────────────────────────────────────────────────────────────

def update_pipeline(company_id: int, **kwargs):
    """Update any pipeline fields for a company. Only whitelisted fields accepted."""
    safe = {k: v for k, v in kwargs.items() if k in ALLOWED_PIPELINE_FIELDS}
    if not safe:
        return
    safe["updated_date"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = get_conn()
    c = conn.cursor()
    # Ensure a pipeline row exists
    c.execute("INSERT OR IGNORE INTO pipeline (company_id) VALUES (?)", (company_id,))
    set_clause = ", ".join(f"{k} = ?" for k in safe)
    c.execute(
        f"UPDATE pipeline SET {set_clause} WHERE company_id = ?",
        list(safe.values()) + [company_id],
    )
    conn.commit()
    conn.close()


def save_research(company_id: int, result: dict):
    """Persist agent research output to the pipeline row."""
    update_pipeline(
        company_id,
        use_case=result.get("use_case", ""),
        target_team=result.get("target_team", ""),
        target_persona=result.get("target_persona", ""),
        why_now=result.get("why_now", ""),
        priority=result.get("priority_score", 3),
        next_touch_type=result.get("next_touch", ""),
        status="draft_ready",
        last_research_date=datetime.now().strftime("%Y-%m-%d"),
    )


def save_draft(company_id: int, draft_data: dict):
    conn = get_conn()
    conn.execute(
        """
        INSERT INTO drafts
            (company_id, email_subject, email_body, persona, next_touch, next_touch_rationale)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            company_id,
            draft_data.get("email_subject", ""),
            draft_data.get("email_body", ""),
            draft_data.get("persona", ""),
            draft_data.get("next_touch", ""),
            draft_data.get("next_touch_rationale", ""),
        ),
    )
    conn.commit()
    conn.close()


def update_draft_status(draft_id: int, status: str):
    conn = get_conn()
    conn.execute("UPDATE drafts SET status = ? WHERE id = ?", (status, draft_id))
    conn.commit()
    conn.close()


def update_notes(company_id: int, notes: str):
    update_pipeline(company_id, notes=notes)


def add_activity(company_id: int, action: str, details: str = ""):
    conn = get_conn()
    conn.execute(
        "INSERT INTO activity_log (company_id, action, details) VALUES (?, ?, ?)",
        (company_id, action, details),
    )
    conn.commit()
    conn.close()


def save_contact(company_id: int, contact: dict):
    conn = get_conn()
    conn.execute(
        """
        INSERT INTO contacts (company_id, name, title, email, linkedin, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (
            company_id,
            contact.get("name", ""),
            contact.get("title", ""),
            contact.get("email", ""),
            contact.get("linkedin", ""),
            contact.get("notes", ""),
        ),
    )
    conn.commit()
    conn.close()
