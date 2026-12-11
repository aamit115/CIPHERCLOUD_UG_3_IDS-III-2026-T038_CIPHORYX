import base64, json, os, socket, threading, uuid, datetime
from database import db_module
SERVER_IP = "0.0.0.0"
SERVER_PORT = 5050
BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STORAGE_ROOT = os.path.join(BASE_DIR, "storage")
SESSIONS = {}
LOCK = threading.RLock()
file_array = []
activity_stack = []
request_queue = []
file_hash = {}
# Storage Setup
def setup_storage():
    os.makedirs(STORAGE_ROOT, exist_ok=True)
# File Category
def category_for(name):
    ext = os.path.splitext(name)[1].lower()
    if ext in {'.pdf', '.doc', '.docx', '.txt', '.rtf', '.xlsx', '.csv', '.pptx'}: return 'documents'
    if ext in {'.png', '.jpg', '.jpeg', '.gif', '.bmp', '.webp', '.svg'}: return 'images'
    if ext in {'.mp4', '.mkv', '.avi', '.mov', '.webm'}: return 'videos'
    return 'others'
# Socket Communication
def recv_json(sock):
    chunks = []
    while True:
        data = sock.recv(65536)
        if not data: break
        chunks.append(data)
    if not chunks: return {}
    return json.loads(b''.join(chunks).decode('utf-8'))
def send_json(sock, result):
    sock.sendall(json.dumps(result, ensure_ascii=False).encode('utf-8'))
# User Authentication
def user_for(payload):
    token = payload.get('session_token')
    if not token: return None
    username = SESSIONS.get(token)
    return db_module.get_user(username) if username else None
def require_user(payload):
    user = user_for(payload)
    if not user: return None, {'status': 'error', 'message': 'Please sign in again.'}
    return user, None
# Main Request Handler
def handle(payload):
    action = str(payload.get('action') or payload.get('command') or '').upper()
    username = str(payload.get('username', '')).strip()
    password = str(payload.get('password', ''))
    # Registration
    if action == 'REGISTER':
        if not username or not password: return {'status': 'error', 'message': 'Username and password are required.'}
        if username.lower() == 'admin': return {'status': 'error', 'message': 'This username is reserved.'}

        new_user_id = db_module.register_user(username, password)
        if new_user_id is not None:
            user_storage = os.path.join(STORAGE_ROOT, f'user_{new_user_id}')
            os.makedirs(user_storage, exist_ok=True)
            db_module.log_user_action(username, 'registered')
            return {'status': 'success', 'message': 'Registration successful. Please sign in.', 'user_id': new_user_id, 'username': username, 'storage_path': os.path.relpath(user_storage, BASE_DIR).replace(os.sep, '/')}
        return {'status': 'error', 'message': 'Username already exists.'}
    # Login
    if action == 'LOGIN':
        if not db_module.check_login(username, password): return {'status': 'error', 'message': 'Invalid username or password.'}
        user = db_module.get_user(username)
        token = uuid.uuid4().hex
        with LOCK: SESSIONS[token] = username
        db_module.log_user_action(username, 'login')
        return {'status': 'success', 'message': 'Login successful.', 'user_id': user['user_id'], 'username': username, 'is_admin': bool(user['is_admin']), 'session_token': token}
    # Logout
    if action == 'LOGOUT':
        with LOCK: SESSIONS.pop(payload.get('session_token'), None)
        return {'status': 'success', 'message': 'Logged out.'}
    user, err = require_user(payload)
    if err: return err
    is_admin = bool(user['is_admin'])
    owner = user['username']
    # List Files
    if action == 'LIST_FILES':
        rows = db_module.get_all_files(None if is_admin else owner)
        files = []
        for r in rows:
            files.append({'file_id': r['file_id'], 'user_id': (db_module.get_user(r['owner']) or {}).get('user_id'), 'original_name': r['filename'], 'stored_name': os.path.basename(r['filepath']), 'file_type': os.path.splitext(r['filename'])[1].lstrip('.').lower() or 'file', 'file_size': r.get('file_size') or (os.path.getsize(r['filepath']) if os.path.isfile(r['filepath']) else 0), 'created_at': r.get('created_at') or '-'})
        return {'status': 'success', 'files': files}
    # File Upload
    if action == 'UPLOAD_START':
        name = os.path.basename(str(payload.get('filename') or '')).strip()
        data = payload.get('file_data', payload.get('filedata', ''))
        if not name or not isinstance(data, str): return {'status': 'error', 'message': 'A valid filename and file are required.'}

        try:
            raw = base64.b64decode(data, validate=True)
        except Exception:
            return {'status': 'error', 'message': 'Invalid uploaded file data.'}

        folder = os.path.join(STORAGE_ROOT, 'user_' + str(user['user_id']), category_for(name))
        os.makedirs(folder, exist_ok=True)
        stored = f'{uuid.uuid4().hex}_{name}'
        path = os.path.join(folder, stored)

        with open(path, 'wb') as f: f.write(raw)

        db_module.add_file_record(name, category_for(name), path, owner, len(raw))
        db_module.log_user_action(owner, 'uploaded ' + name)
        return {'status': 'success', 'message': 'File uploaded successfully.'}

    # File Download
    if action == 'DOWNLOAD_START':
        if is_admin: return {'status': 'error', 'message': 'Admin metadata policy does not allow access to private file contents.'}

        try:
            fid = int(payload.get('file_id'))
        except (TypeError, ValueError):
            return {'status': 'error', 'message': 'Invalid file ID.'}

        rows = db_module.get_all_files(owner)
        row = next((r for r in rows if r['file_id'] == fid), None)
        if not row: return {'status': 'error', 'message': 'File not found or access denied.'}

        try:
            with open(row['filepath'], 'rb') as f: data = base64.b64encode(f.read()).decode('ascii')
        except OSError:
            return {'status': 'error', 'message': 'Stored file is missing.'}

        return {'status': 'success', 'filename': row['filename'], 'file_type': os.path.splitext(row['filename'])[1].lstrip('.').lower(), 'file_size': row.get('file_size', 0), 'file_data': data}

    # File Deletion
    if action == 'DELETE_FILE':
        try:
            fid = int(payload.get('file_id'))
        except (TypeError, ValueError):
            return {'status': 'error', 'message': 'Invalid file ID.'}

        rows = db_module.get_all_files(None if is_admin else owner)
        row = next((r for r in rows if r['file_id'] == fid), None)
        if not row: return {'status': 'error', 'message': 'File not found or access denied.'}

        try:
            if os.path.isfile(row['filepath']): os.remove(row['filepath'])
        except OSError as e:
            return {'status': 'error', 'message': str(e)}

        db_module.remove_file_record(fid)
        db_module.log_user_action(owner, 'deleted ' + row['filename'])
        return {'status': 'success', 'message': 'File deleted.'}

    # Account Deletion
    if action == 'DELETE_ACCOUNT':
        if is_admin: return {'status': 'error', 'message': 'Administrator account cannot be deleted here.'}

        rows = db_module.get_all_files(owner)
        for r in rows:
            try:
                if os.path.isfile(r['filepath']): os.remove(r['filepath'])
            except OSError:
                pass
            db_module.remove_file_record(r['file_id'])

        with db_module.connect() as conn:
            conn.execute("DELETE FROM users WHERE username=?", (owner,))

        import shutil
        user_storage = os.path.join(STORAGE_ROOT, f'user_{user["user_id"]}')
        if os.path.isdir(user_storage): shutil.rmtree(user_storage, ignore_errors=True)

        with LOCK:
            for t, n in list(SESSIONS.items()):
                if n == owner: SESSIONS.pop(t, None)

        return {'status': 'success', 'message': 'Account deleted.'}

    # Admin Operations and DSA Statistics
    if action.startswith('ADMIN_') or action == 'DSA_STATS':
        if not is_admin: return {'status': 'error', 'message': 'Administrator access required.'}

        # Get Users
        if action == 'ADMIN_GET_USERS':
            return {'status': 'success', 'users': [{'user_id': u['user_id'], 'username': u['username'], 'is_admin': bool(u['is_admin'])} for u in db_module.get_users()]}

        # Get All Files
        if action == 'ADMIN_GET_ALL_FILES':
            rows = db_module.get_all_files()
            files = []
            for r in rows:
                u = db_module.get_user(r['owner']) or {}
                files.append({'file_id': r['file_id'], 'user_id': u.get('user_id'), 'original_name': r['filename'], 'stored_name': os.path.basename(r['filepath']), 'file_size': r.get('file_size') or 0, 'created_at': r.get('created_at') or '-'})
            return {'status': 'success', 'files': files}

        # Get Audit Logs with Timestamp
        if action == 'ADMIN_GET_AUDIT_LOGS':
            logs = []
            for l in db_module.get_logs():
                user_data = db_module.get_user(l['username']) or {}
                logs.append({'log_id': l['log_id'], 'user_id': user_data.get('user_id', '-'), 'action': l['action'], 'target_file_id': '-', 'status': 'Success', 'timestamp': l.get('timestamp') or '-'})
            return {'status': 'success', 'logs': logs}

        # Delete User
        if action == 'ADMIN_DELETE_USER':
            try:
                target = int(payload.get('target_user_id'))
            except (TypeError, ValueError):
                return {'status': 'error', 'message': 'Invalid user ID.'}

            target_user = next((u for u in db_module.get_users() if u['user_id'] == target), None)
            if not target_user or target_user['is_admin']: return {'status': 'error', 'message': 'User not found or protected.'}

            for r in db_module.get_all_files(target_user['username']):
                try:
                    if os.path.isfile(r['filepath']): os.remove(r['filepath'])
                except OSError:
                    pass
                db_module.remove_file_record(r['file_id'])

            with db_module.connect() as conn:
                conn.execute("DELETE FROM users WHERE user_id=?", (target,))

            import shutil
            user_storage = os.path.join(STORAGE_ROOT, f'user_{target}')
            if os.path.isdir(user_storage): shutil.rmtree(user_storage, ignore_errors=True)

            return {'status': 'success', 'message': 'User deleted.'}

        # DSA Statistics
        if action == 'DSA_STATS':
            rows = db_module.get_all_files()
            return {'status': 'success', 'dynamic_array': rows, 'linked_list': rows, 'undo_stack': activity_stack[-20:], 'request_queue': request_queue[-20:], 'hash_table': {r['filename']: r['file_id'] for r in rows}, 'tree_hierarchy': {'storage': [r['filename'] for r in rows]}}

    return {'status': 'error', 'message': f'Unsupported action: {action}'}

# Client Handler
def handle_client(sock, addr):
    try:
        payload = recv_json(sock)
        with LOCK:
            request_queue.append({'peer': str(addr), 'action': payload.get('action', payload.get('command', ''))})
            if len(request_queue) > 100: del request_queue[:-100]

        result = handle(payload)
        send_json(sock, result)

    except Exception as exc:
        try: send_json(sock, {'status': 'error', 'message': str(exc)})
        except OSError: pass
        print(f'[SERVER] Request from {addr} failed: {exc}')

    finally:
        sock.close()

# Server Startup
def start_server():
    setup_storage()
    db_module.init_db()

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.bind((SERVER_IP, SERVER_PORT))
        sock.listen(20)
        print(f'CipherCloud server running on {SERVER_IP}:{SERVER_PORT}...', flush=True)

        while True:
            client, addr = sock.accept()
            threading.Thread(target=handle_client, args=(client, addr), daemon=True).start()

if __name__ == '__main__':
    start_server()
