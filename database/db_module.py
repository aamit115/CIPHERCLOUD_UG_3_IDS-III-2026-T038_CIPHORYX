import os, sqlite3, datetime

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DB_PATH = os.path.join(BASE_DIR, "ciphercloud.db")

def connect():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with connect() as conn:
        conn.execute("CREATE TABLE IF NOT EXISTS users (user_id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE NOT NULL, password TEXT NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS files (file_id INTEGER PRIMARY KEY AUTOINCREMENT, filename TEXT NOT NULL, category TEXT, filepath TEXT NOT NULL, owner TEXT NOT NULL)")
        conn.execute("CREATE TABLE IF NOT EXISTS logs (log_id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT NOT NULL, action TEXT NOT NULL)")
        # Keep compatibility with databases created by earlier project versions.
        cols = {r[1] for r in conn.execute("PRAGMA table_info(users)")}
        if 'is_admin' not in cols:
            conn.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")
        fcols = {r[1] for r in conn.execute("PRAGMA table_info(files)")}
        if 'file_size' not in fcols:
            conn.execute("ALTER TABLE files ADD COLUMN file_size INTEGER NOT NULL DEFAULT 0")
        if 'created_at' not in fcols:
            conn.execute("ALTER TABLE files ADD COLUMN created_at TEXT")
        # Reserve admin account; password is intentionally the requested demo credential.
        conn.execute("INSERT OR IGNORE INTO users(user_id,username,password,is_admin) VALUES(999,'admin','admin',1)")
        conn.execute("UPDATE users SET is_admin=1 WHERE username='admin'")
        # Seed three regular test users for the demo. Existing accounts are preserved.
        conn.execute("INSERT OR IGNORE INTO users(user_id,username,password,is_admin) VALUES(1,'user1','user1',0)")
        conn.execute("INSERT OR IGNORE INTO users(user_id,username,password,is_admin) VALUES(1001,'user2','user2',0)")
        conn.execute("INSERT OR IGNORE INTO users(user_id,username,password,is_admin) VALUES(1002,'user3','user3',0)")
        conn.execute("DELETE FROM users WHERE username='user' AND is_admin=0")

def register_user(username, password):
    """Create a regular user and return its unique, monotonically increasing user ID.

    SQLite AUTOINCREMENT assigns the next ID after the largest ID ever used,
    so deleted accounts' IDs are not reused.
    Returns None if the username already exists or cannot be registered.
    """
    try:
        with connect() as conn:
            cursor = conn.execute(
                "INSERT INTO users(username,password,is_admin) VALUES(?,?,0)",
                (username, password),
            )
            return int(cursor.lastrowid)
    except sqlite3.IntegrityError:
        return None

def check_login(username, password):
    with connect() as conn:
        return conn.execute("SELECT 1 FROM users WHERE username=? AND password=?", (username,password)).fetchone() is not None

def add_file_record(filename, category, filepath, owner, file_size=0):
    with connect() as conn:
        conn.execute("INSERT INTO files(filename,category,filepath,owner,file_size,created_at) VALUES(?,?,?,?,?,?)",
                     (filename,category,filepath,owner,int(file_size),datetime.datetime.now().isoformat(timespec='seconds')))

def remove_file_record(file_id, owner=None):
    with connect() as conn:
        if owner is None: conn.execute("DELETE FROM files WHERE file_id=?", (file_id,))
        else: conn.execute("DELETE FROM files WHERE file_id=? AND owner=?", (file_id,owner))

def get_all_files(owner=None):
    with connect() as conn:
        if owner is None: rows=conn.execute("SELECT * FROM files ORDER BY file_id DESC").fetchall()
        else: rows=conn.execute("SELECT * FROM files WHERE owner=? ORDER BY file_id DESC", (owner,)).fetchall()
        return [dict(r) for r in rows]

def get_users():
    with connect() as conn:
        return [dict(r) for r in conn.execute("SELECT user_id,username,is_admin FROM users ORDER BY user_id").fetchall()]

def get_user(username):
    with connect() as conn:
        row=conn.execute("SELECT user_id,username,is_admin FROM users WHERE username=?",(username,)).fetchone()
        return dict(row) if row else None

def log_user_action(username, action):
    with connect() as conn:
        conn.execute("INSERT INTO logs(username,action) VALUES(?,?)", (username,action))

def get_logs():
    with connect() as conn:
        return [dict(r) for r in conn.execute("SELECT log_id,username,action FROM logs ORDER BY log_id DESC LIMIT 500").fetchall()]
