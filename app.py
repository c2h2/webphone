from flask import Flask, render_template, jsonify, request
from flask_socketio import SocketIO, emit, join_room, leave_room
from flask_cors import CORS
import random
import string
import sqlite3
import json
from datetime import datetime
import threading
import time

app = Flask(__name__)
app.config['SECRET_KEY'] = 'webphone_secret_key_' + ''.join(random.choices(string.ascii_letters, k=16))
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')
CORS(app)

MAX_USERS = 10
active_users = {}
user_connections = {}

def generate_username():
    adjectives = ['Swift', 'Bright', 'Cool', 'Smart', 'Quick', 'Bold', 'Calm', 'Kind', 'Wise', 'Epic']
    nouns = ['Fox', 'Eagle', 'Wolf', 'Lion', 'Bear', 'Tiger', 'Hawk', 'Owl', 'Star', 'Moon']
    return f"{random.choice(adjectives)}{random.choice(nouns)}{random.randint(10, 99)}"

def get_db_connection():
    conn = sqlite3.connect('chat.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            session_id TEXT NOT NULL,
            joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    ''')
    conn.commit()
    conn.close()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/join', methods=['GET'])
def join_chat():
    if len(active_users) >= MAX_USERS:
        return jsonify({'error': 'Room is full', 'max_users': MAX_USERS}), 403
    
    username = generate_username()
    while username in active_users:
        username = generate_username()
    
    session_id = request.sid if hasattr(request, 'sid') else ''.join(random.choices(string.ascii_letters + string.digits, k=16))
    
    conn = get_db_connection()
    try:
        conn.execute('INSERT INTO users (username, session_id) VALUES (?, ?)', (username, session_id))
        conn.commit()
    except sqlite3.IntegrityError:
        pass
    conn.close()
    
    return jsonify({
        'username': username,
        'session_id': session_id,
        'users_count': len(active_users),
        'max_users': MAX_USERS
    })

@app.route('/api/users', methods=['GET'])
def get_users():
    return jsonify({
        'users': list(active_users.keys()),
        'count': len(active_users),
        'max_users': MAX_USERS
    })

@app.route('/api/messages', methods=['GET'])
def get_messages():
    conn = get_db_connection()
    messages = conn.execute(
        'SELECT username, message, timestamp FROM messages ORDER BY timestamp DESC LIMIT 50'
    ).fetchall()
    conn.close()
    
    return jsonify([{
        'username': msg['username'],
        'message': msg['message'],
        'timestamp': msg['timestamp']
    } for msg in messages])

@socketio.on('connect')
def handle_connect():
    print(f'Client connected: {request.sid}')
    emit('connected', {'data': 'Connected to WebPhone server'})

@socketio.on('disconnect')
def handle_disconnect():
    print(f'Client disconnected: {request.sid}')
    username = None
    for user, sid in user_connections.items():
        if sid == request.sid:
            username = user
            break
    
    if username and username in active_users:
        del active_users[username]
        if username in user_connections:
            del user_connections[username]
        
        conn = get_db_connection()
        conn.execute('UPDATE users SET is_active = 0 WHERE username = ?', (username,))
        conn.commit()
        conn.close()
        
        emit('user_left', {
            'username': username,
            'users_count': len(active_users),
            'users': list(active_users.keys())
        }, broadcast=True)

@socketio.on('join_room')
def handle_join_room(data):
    username = data.get('username')
    
    if len(active_users) >= MAX_USERS:
        emit('error', {'message': 'Room is full'})
        return
    
    if username and username not in active_users:
        active_users[username] = {
            'session_id': request.sid,
            'joined_at': datetime.now().isoformat()
        }
        user_connections[username] = request.sid
        
        join_room('main_room')
        
        emit('user_joined', {
            'username': username,
            'users_count': len(active_users),
            'users': list(active_users.keys())
        }, room='main_room')
        
        conn = get_db_connection()
        conn.execute('UPDATE users SET is_active = 1 WHERE username = ?', (username,))
        conn.commit()
        conn.close()
        
        print(f'User {username} joined room. Total users: {len(active_users)}')

@socketio.on('leave_room')
def handle_leave_room(data):
    username = data.get('username')
    
    if username and username in active_users:
        del active_users[username]
        if username in user_connections:
            del user_connections[username]
        
        leave_room('main_room')
        
        emit('user_left', {
            'username': username,
            'users_count': len(active_users),
            'users': list(active_users.keys())
        }, room='main_room')
        
        conn = get_db_connection()
        conn.execute('UPDATE users SET is_active = 0 WHERE username = ?', (username,))
        conn.commit()
        conn.close()
        
        print(f'User {username} left room. Total users: {len(active_users)}')

@socketio.on('message')
def handle_message(data):
    username = data.get('username')
    message = data.get('message', '').strip()
    
    if not username or not message or username not in active_users:
        return
    
    if len(message) > 500:
        message = message[:500]
    
    conn = get_db_connection()
    conn.execute('INSERT INTO messages (username, message) VALUES (?, ?)', (username, message))
    conn.commit()
    conn.close()
    
    emit('message', {
        'username': username,
        'message': message,
        'timestamp': datetime.now().isoformat()
    }, room='main_room')

@socketio.on('webrtc_offer')
def handle_webrtc_offer(data):
    target_user = data.get('target')
    offer = data.get('offer')
    sender = data.get('sender')
    
    if target_user in user_connections:
        emit('webrtc_offer', {
            'sender': sender,
            'offer': offer
        }, room=user_connections[target_user])

@socketio.on('webrtc_answer')
def handle_webrtc_answer(data):
    target_user = data.get('target')
    answer = data.get('answer')
    sender = data.get('sender')
    
    if target_user in user_connections:
        emit('webrtc_answer', {
            'sender': sender,
            'answer': answer
        }, room=user_connections[target_user])

@socketio.on('webrtc_ice')
def handle_webrtc_ice(data):
    target_user = data.get('target')
    ice_candidate = data.get('ice_candidate')
    sender = data.get('sender')
    
    if target_user in user_connections:
        emit('webrtc_ice', {
            'sender': sender,
            'ice_candidate': ice_candidate
        }, room=user_connections[target_user])

@socketio.on('get_users')
def handle_get_users():
    emit('users_list', {
        'users': list(active_users.keys()),
        'count': len(active_users)
    })

def cleanup_inactive_users():
    while True:
        time.sleep(300)
        current_time = datetime.now()
        inactive_users = []
        
        for username, user_data in active_users.items():
            joined_time = datetime.fromisoformat(user_data['joined_at'])
            if (current_time - joined_time).total_seconds() > 3600:
                inactive_users.append(username)
        
        for username in inactive_users:
            if username in active_users:
                del active_users[username]
            if username in user_connections:
                del user_connections[username]

if __name__ == '__main__':
    init_db()
    
    cleanup_thread = threading.Thread(target=cleanup_inactive_users, daemon=True)
    cleanup_thread.start()
    
    print("WebPhone server starting on http://localhost:5000")
    print(f"Max users per room: {MAX_USERS}")
    socketio.run(app, host='0.0.0.0', port=5000, debug=True, allow_unsafe_werkzeug=True)