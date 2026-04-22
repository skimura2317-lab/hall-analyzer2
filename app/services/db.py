import csv
import sqlite3
from pathlib import Path
from typing import Iterable

from app.config import DB_PATH

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_int_prefix(value: str) -> int:
    s = str(value or "").strip()
    digits = ""
    for ch in s:
        if ch.isdigit():
            digits += ch
        else:
            break
    return int(digits) if digits else 0

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        '''
        CREATE TABLE IF NOT EXISTS daily_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            play_date TEXT NOT NULL,
            hall_name TEXT NOT NULL,
            machine_name TEXT NOT NULL,
            unit_no TEXT NOT NULL,
            diff INTEGER NOT NULL,
            event_name TEXT DEFAULT '',
            normalized_event_name TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        '''
    )
    cur.execute(
        '''
        CREATE TABLE IF NOT EXISTS event_aliases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            alias_name TEXT NOT NULL UNIQUE,
            normalized_name TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        '''
    )
    cur.execute("CREATE INDEX IF NOT EXISTS idx_daily_hall_date ON daily_records(hall_name, play_date)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_daily_event ON daily_records(event_name)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_daily_norm_event ON daily_records(normalized_event_name)")
    conn.commit()
    conn.close()

def normalize_event_name(raw_name: str) -> str:
    raw_name = str(raw_name or "").strip()
    if not raw_name:
        return ""
    conn = get_conn()
    row = conn.execute(
        "SELECT normalized_name FROM event_aliases WHERE alias_name = ?",
        (raw_name,)
    ).fetchone()
    conn.close()
    if row:
        return row["normalized_name"]
    return raw_name

def recalc_normalized_events():
    conn = get_conn()
    rows = conn.execute("SELECT id, event_name FROM daily_records").fetchall()
    update_rows = []
    for r in rows:
        update_rows.append((normalize_event_name(r["event_name"]), r["id"]))
    conn.executemany(
        "UPDATE daily_records SET normalized_event_name = ? WHERE id = ?",
        update_rows
    )
    conn.commit()
    conn.close()

def upsert_event_alias(alias_name: str, normalized_name: str):
    alias_name = str(alias_name or "").strip()
    normalized_name = str(normalized_name or "").strip()
    if not alias_name or not normalized_name:
        raise ValueError("alias_name と normalized_name は必須です")
    conn = get_conn()
    conn.execute(
        '''
        INSERT INTO event_aliases(alias_name, normalized_name)
        VALUES (?, ?)
        ON CONFLICT(alias_name) DO UPDATE SET normalized_name = excluded.normalized_name
        ''',
        (alias_name, normalized_name),
    )
    conn.commit()
    conn.close()
    recalc_normalized_events()

def get_event_aliases():
    conn = get_conn()
    rows = conn.execute(
        "SELECT alias_name, normalized_name, created_at FROM event_aliases ORDER BY normalized_name, alias_name"
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def clear_records():
    conn = get_conn()
    conn.execute("DELETE FROM daily_records")
    conn.commit()
    conn.close()

def insert_rows(rows: Iterable[dict]):
    conn = get_conn()
    cur = conn.cursor()
    prepared = []
    for row in rows:
        normalized = normalize_event_name(row.get("event_name", ""))
        prepared.append(
            (
                row["play_date"],
                row["hall_name"],
                row["machine_name"],
                str(row["unit_no"]),
                int(row["diff"]),
                row.get("event_name", ""),
                normalized,
            )
        )
    cur.executemany(
        '''
        INSERT INTO daily_records(play_date, hall_name, machine_name, unit_no, diff, event_name, normalized_event_name)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        ''',
        prepared,
    )
    conn.commit()
    count = cur.rowcount
    conn.close()
    return count

def normalize_row(row: dict) -> dict:
    return {
        "play_date": str(row.get("play_date", "")).strip(),
        "hall_name": str(row.get("hall_name", "")).strip(),
        "machine_name": str(row.get("machine_name", "")).strip(),
        "unit_no": str(row.get("unit_no", "")).strip(),
        "diff": int(float(str(row.get("diff", "0")).strip() or 0)),
        "event_name": str(row.get("event_name", "")).strip(),
    }

def read_csv_file(path: Path) -> list[dict]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = [normalize_row(r) for r in reader]
    required = ["play_date", "hall_name", "machine_name", "unit_no", "diff"]
    if not rows:
        return []
    for key in required:
        if key not in rows[0]:
            raise ValueError(f"必須列が不足しています: {key}")
    rows = [r for r in rows if r["play_date"] and r["hall_name"] and r["machine_name"] and r["unit_no"]]
    return rows

def get_counts():
    conn = get_conn()
    cur = conn.cursor()
    record_count = cur.execute("SELECT COUNT(*) FROM daily_records").fetchone()[0]
    hall_count = cur.execute("SELECT COUNT(DISTINCT hall_name) FROM daily_records").fetchone()[0]
    date_count = cur.execute("SELECT COUNT(DISTINCT play_date) FROM daily_records").fetchone()[0]
    machine_count = cur.execute("SELECT COUNT(DISTINCT machine_name) FROM daily_records").fetchone()[0]
    alias_count = cur.execute("SELECT COUNT(*) FROM event_aliases").fetchone()[0]
    conn.close()
    return {
        "record_count": record_count,
        "hall_count": hall_count,
        "date_count": date_count,
        "machine_count": machine_count,
        "alias_count": alias_count,
    }

def get_halls():
    conn = get_conn()
    rows = conn.execute("SELECT DISTINCT hall_name FROM daily_records ORDER BY hall_name").fetchall()
    conn.close()
    return [r["hall_name"] for r in rows]

def get_dates(hall_name: str | None = None):
    conn = get_conn()
    if hall_name:
        rows = conn.execute(
            "SELECT DISTINCT play_date FROM daily_records WHERE hall_name = ? ORDER BY play_date DESC",
            (hall_name,),
        ).fetchall()
    else:
        rows = conn.execute("SELECT DISTINCT play_date FROM daily_records ORDER BY play_date DESC").fetchall()
    conn.close()
    return [r["play_date"] for r in rows]

def get_events(hall_name: str | None = None):
    conn = get_conn()
    if hall_name:
        rows = conn.execute(
            "SELECT DISTINCT normalized_event_name FROM daily_records WHERE hall_name = ? AND normalized_event_name <> '' ORDER BY normalized_event_name",
            (hall_name,),
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT DISTINCT normalized_event_name FROM daily_records WHERE normalized_event_name <> '' ORDER BY normalized_event_name"
        ).fetchall()
    conn.close()
    return [r["normalized_event_name"] for r in rows]

def get_daily_rows(hall_name: str, play_date: str):
    conn = get_conn()
    rows = conn.execute(
        '''
        SELECT play_date, hall_name, machine_name, unit_no, diff, event_name, normalized_event_name
        FROM daily_records
        WHERE hall_name = ? AND play_date = ?
        ORDER BY CAST(unit_no AS INTEGER), unit_no
        ''',
        (hall_name, play_date),
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_trend_rows(hall_name: str | None = None, normalized_event_name: str | None = None):
    conn = get_conn()
    sql = '''
        SELECT play_date, hall_name, machine_name, unit_no, diff, event_name, normalized_event_name
        FROM daily_records
        WHERE 1=1
    '''
    params = []
    if hall_name:
        sql += " AND hall_name = ?"
        params.append(hall_name)
    if normalized_event_name:
        sql += " AND normalized_event_name = ?"
        params.append(normalized_event_name)
    sql += " ORDER BY play_date DESC, hall_name, CAST(unit_no AS INTEGER), unit_no"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_history_groups():
    conn = get_conn()
    rows = conn.execute(
        '''
        SELECT play_date, hall_name, event_name, normalized_event_name,
               COUNT(*) AS count,
               ROUND(AVG(diff)) AS avg_diff,
               ROUND(100.0 * SUM(CASE WHEN diff > 0 THEN 1 ELSE 0 END) / COUNT(*), 1) AS win_rate
        FROM daily_records
        GROUP BY play_date, hall_name, event_name, normalized_event_name
        ORDER BY play_date DESC, hall_name
        '''
    ).fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_prediction_rows(hall_name: str, normalized_event_name: str | None = None, exclude_date: str | None = None):
    conn = get_conn()
    sql = '''
        SELECT play_date, hall_name, machine_name, unit_no, diff, event_name, normalized_event_name
        FROM daily_records
        WHERE hall_name = ?
    '''
    params = [hall_name]
    if normalized_event_name:
        sql += " AND normalized_event_name = ?"
        params.append(normalized_event_name)
    if exclude_date:
        sql += " AND play_date <> ?"
        params.append(exclude_date)
    sql += " ORDER BY play_date DESC, CAST(unit_no AS INTEGER), unit_no"
    rows = conn.execute(sql, params).fetchall()
    conn.close()
    return [dict(r) for r in rows]
