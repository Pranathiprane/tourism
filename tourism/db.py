"""Server-side PostgreSQL connection for Supabase."""
import os
import streamlit as st
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv

load_dotenv()

def _database_url():
    url = os.getenv("SUPABASE_DB_URL")
    if not url:
        try:
            url = st.secrets.get("supabase", {}).get("db_url")
        except Exception:
            url = None
    if not url:
        raise RuntimeError("SUPABASE_DB_URL missing. Copy .env.example to .env and add your Supabase PostgreSQL URI.")
    return url

def get_connection():
    return psycopg2.connect(_database_url(), sslmode="require", connect_timeout=15)

def query(sql, params=None, fetch=True):
    conn = get_connection()
    try:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(sql, params or ())
            rows = [dict(r) for r in cur.fetchall()] if fetch and cur.description else []
        conn.commit()
        return rows
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def execute(sql, params=None):
    conn = get_connection()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            result = None
            if cur.description:
                row = cur.fetchone()
                result = row[0] if row else None
            elif sql.lstrip().upper().startswith("INSERT"):
                cur.execute("SELECT LASTVAL()")
                result = cur.fetchone()[0]
        conn.commit()
        return result
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def test_connection():
    rows = query("SELECT current_database() AS database, current_user AS user")
    return rows[0]
