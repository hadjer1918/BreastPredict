import sqlite3, os, json

DB_PATH = os.path.join(os.path.dirname(__file__), 'instance', 'breastpredict.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    c = conn.cursor()

    c.execute('''CREATE TABLE IF NOT EXISTS patients (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        age INTEGER,
        gender TEXT,
        dob TEXT,
        phone TEXT,
        email TEXT,
        notes TEXT,
        created_at TEXT DEFAULT (datetime('now'))
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS scans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        patient_id INTEGER NOT NULL,
        filename TEXT NOT NULL,
        scan_type TEXT DEFAULT 'mammography',
        uploaded_at TEXT DEFAULT (datetime('now')),
        status TEXT DEFAULT 'pending',
        FOREIGN KEY (patient_id) REFERENCES patients(id)
    )''')

    c.execute('''CREATE TABLE IF NOT EXISTS results (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        scan_id INTEGER NOT NULL,
        malignancy_score REAL,
        risk_level TEXT,
        stage TEXT,
        zones TEXT,
        zone_count INTEGER,
        largest_lesion_cm REAL,
        birads TEXT,
        recommendation TEXT,
        confidence_seg REAL,
        confidence_cls REAL,
        confidence_loc REAL,
        doctor_notes TEXT,
        annotations TEXT,
        analyzed_at TEXT DEFAULT (datetime('now')),
        FOREIGN KEY (scan_id) REFERENCES scans(id)
    )''')

    # Demo patients
    c.execute("SELECT COUNT(*) FROM patients")
    if c.fetchone()[0] == 0:
        demo = [
            ('Amira Benali',  42, 'Female', '1982-03-14', '+213 550 123456', 'amira@example.com',  'Family history of breast cancer'),
            ('Fatima Zahra',  55, 'Female', '1969-07-22', '+213 661 234567', 'fatima@example.com', 'Routine annual screening'),
            ('Nadia Khelifi', 38, 'Female', '1986-11-05', '+213 770 345678', 'nadia@example.com',  'Reported lump, referred by GP'),
        ]
        c.executemany("INSERT INTO patients (name,age,gender,dob,phone,email,notes) VALUES (?,?,?,?,?,?,?)", demo)

    conn.commit()
    conn.close()


# ── Patients ──────────────────────────────────────────────────

def get_all_patients():
    conn = get_db()
    rows = conn.execute('''
        SELECT p.*, COUNT(s.id) as scan_count,
               MAX(s.uploaded_at) as last_scan,
               MAX(r.risk_level) as last_risk
        FROM patients p
        LEFT JOIN scans s ON s.patient_id = p.id
        LEFT JOIN results r ON r.scan_id = s.id
        GROUP BY p.id ORDER BY p.created_at DESC
    ''').fetchall()
    conn.close()
    return [dict(r) for r in rows]

def get_patient(pid):
    conn = get_db()
    p = conn.execute("SELECT * FROM patients WHERE id=?", (pid,)).fetchone()
    scans = conn.execute('''
        SELECT s.*, r.malignancy_score, r.risk_level, r.stage
        FROM scans s LEFT JOIN results r ON r.scan_id = s.id
        WHERE s.patient_id=? ORDER BY s.uploaded_at DESC
    ''', (pid,)).fetchall()
    conn.close()
    if not p: return None, []
    return dict(p), [dict(s) for s in scans]

def create_patient(data):
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO patients (name,age,gender,dob,phone,email,notes) VALUES (?,?,?,?,?,?,?)",
              (data.get('name'), data.get('age'), data.get('gender'), data.get('dob'),
               data.get('phone'), data.get('email'), data.get('notes')))
    pid = c.lastrowid
    conn.commit(); conn.close()
    return pid

def update_patient(pid, data):
    conn = get_db()
    conn.execute("UPDATE patients SET name=?,age=?,gender=?,dob=?,phone=?,email=?,notes=? WHERE id=?",
                 (data.get('name'), data.get('age'), data.get('gender'), data.get('dob'),
                  data.get('phone'), data.get('email'), data.get('notes'), pid))
    conn.commit(); conn.close()

def delete_patient(pid):
    conn = get_db()
    conn.execute("DELETE FROM patients WHERE id=?", (pid,))
    conn.commit(); conn.close()


# ── Scans ─────────────────────────────────────────────────────

def create_scan(patient_id, filename):
    conn = get_db()
    c = conn.cursor()
    c.execute("INSERT INTO scans (patient_id, filename) VALUES (?,?)", (patient_id, filename))
    sid = c.lastrowid
    conn.commit(); conn.close()
    return sid

def get_scan(sid):
    conn = get_db()
    row = conn.execute('''
        SELECT s.*, r.malignancy_score, r.risk_level, r.stage, r.zones,
               r.zone_count, r.largest_lesion_cm, r.birads, r.recommendation,
               r.confidence_seg, r.confidence_cls, r.confidence_loc,
               r.doctor_notes, r.analyzed_at,
               p.name as patient_name, p.id as patient_id
        FROM scans s
        LEFT JOIN results r ON r.scan_id = s.id
        LEFT JOIN patients p ON p.id = s.patient_id
        WHERE s.id=?
    ''', (sid,)).fetchone()
    conn.close()
    return dict(row) if row else None


# ── Results ───────────────────────────────────────────────────

def save_result(scan_id, data):
    conn = get_db()
    conn.execute("DELETE FROM results WHERE scan_id=?", (scan_id,))
    conn.execute('''INSERT INTO results
        (scan_id, malignancy_score, risk_level, stage, zones, zone_count,
         largest_lesion_cm, birads, recommendation,
         confidence_seg, confidence_cls, confidence_loc, analyzed_at)
        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,datetime('now'))''',
        (scan_id, data['malignancy_score'], data['risk_level'], data['stage'],
         json.dumps(data['zones']), data['zone_count'], data['largest_lesion_cm'],
         data['birads'], data['recommendation'],
         data['confidence_seg'], data['confidence_cls'], data['confidence_loc']))
    conn.execute("UPDATE scans SET status='analyzed' WHERE id=?", (scan_id,))
    conn.commit(); conn.close()

def save_doctor_notes(scan_id, notes, annotations):
    conn = get_db()
    conn.execute("UPDATE results SET doctor_notes=?, annotations=? WHERE scan_id=?",
                 (notes, json.dumps(annotations), scan_id))
    conn.commit(); conn.close()