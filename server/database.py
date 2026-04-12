import sqlite3
import uuid
import os
from datetime import datetime

db_path = os.path.join(os.path.dirname(__file__), "data", "campus_resolved.db")


def init_db():
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('''
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tracking_id TEXT UNIQUE,
            student_name TEXT,
            description TEXT,
            category TEXT,
            department TEXT,
            executive TEXT,
            status TEXT DEFAULT 'Submitted',
            priority TEXT,
            confidence REAL,
            resolution TEXT,
            feedback TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Column upgrades for existing databases
    try:
        cur.execute('ALTER TABLE complaints ADD COLUMN image_url TEXT')
    except:
        pass
    
    try:
        cur.execute('ALTER TABLE complaints ADD COLUMN feedback TEXT')
    except:
        pass

    try:
        cur.execute('ALTER TABLE complaints ADD COLUMN suggested_resolution TEXT')
    except:
        pass
        
    try:
        cur.execute('ALTER TABLE complaints ADD COLUMN duplicate_count INTEGER DEFAULT 0')
    except:
        pass

    conn.commit()
    conn.close()


def add_complaint(description, category, department, executive, priority, confidence, student_name="Anonymous", image_url=None, suggested_resolution="", duplicate_count=0):
    tid = "CPS-" + str(uuid.uuid4())[:8].upper()
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('''
        INSERT INTO complaints 
        (tracking_id, student_name, description, category, department, executive, priority, confidence, image_url, suggested_resolution, duplicate_count)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (tid, student_name, description, category, department, executive, priority, confidence, image_url, suggested_resolution, duplicate_count))
    conn.commit()
    conn.close()
    return tid


def get_all_complaints():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute('SELECT * FROM complaints ORDER BY created_at DESC')
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def get_complaints_by_student(name):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute('SELECT * FROM complaints WHERE student_name = ? ORDER BY created_at DESC', (name,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows


def update_complaint_status(tid, status, resolution=""):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('''
        UPDATE complaints 
        SET status = ?, resolution = ?, updated_at = CURRENT_TIMESTAMP
        WHERE tracking_id = ?
    ''', (status, resolution, tid))
    conn.commit()
    conn.close()


def add_feedback(tid, feedback_text):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('''
        UPDATE complaints 
        SET feedback = ?, updated_at = CURRENT_TIMESTAMP
        WHERE tracking_id = ?
    ''', (feedback_text, tid))
    conn.commit()
    conn.close()


def get_recent_unresolved_complaints(category):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute('''
        SELECT tracking_id, description 
        FROM complaints 
        WHERE category = ? AND status != 'Resolved'
        ORDER BY created_at DESC LIMIT 10
    ''', (category,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def increment_duplicate_count(tid):
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('''
        UPDATE complaints 
        SET duplicate_count = duplicate_count + 1, updated_at = CURRENT_TIMESTAMP
        WHERE tracking_id = ?
    ''', (tid,))
    conn.commit()
    
    # Fetch updated count
    cur.execute('SELECT duplicate_count FROM complaints WHERE tracking_id = ?', (tid,))
    count = cur.fetchone()[0]
    conn.close()
    return count

def get_dashboard_stats():
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute('SELECT category, COUNT(*) FROM complaints GROUP BY category')
    by_category = dict(cur.fetchall())
    cur.execute('SELECT status, COUNT(*) FROM complaints GROUP BY status')
    by_status = dict(cur.fetchall())
    conn.close()
    return by_category, by_status
