import sqlite3
import os
from datetime import datetime

DATABASE_NAME = 'chat.db'

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            session_id TEXT NOT NULL,
            joined_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            last_active DATETIME DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1,
            UNIQUE(username)
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            message_type TEXT DEFAULT 'text'
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS chat_rooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            room_name TEXT DEFAULT 'main_room',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            max_users INTEGER DEFAULT 10,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    conn.execute('''
        CREATE TABLE IF NOT EXISTS user_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            session_start DATETIME DEFAULT CURRENT_TIMESTAMP,
            session_end DATETIME,
            duration_minutes INTEGER,
            room_name TEXT DEFAULT 'main_room'
        )
    ''')
    
    conn.execute('''
        CREATE INDEX IF NOT EXISTS idx_messages_timestamp 
        ON messages(timestamp DESC)
    ''')
    
    conn.execute('''
        CREATE INDEX IF NOT EXISTS idx_users_active 
        ON users(is_active, last_active)
    ''')
    
    conn.execute('''
        CREATE INDEX IF NOT EXISTS idx_username_session 
        ON users(username, session_id)
    ''')
    
    try:
        conn.execute('''
            INSERT OR IGNORE INTO chat_rooms (room_name, max_users) 
            VALUES ('main_room', 10)
        ''')
    except sqlite3.Error:
        pass
    
    conn.commit()
    conn.close()
    
    print(f"Database '{DATABASE_NAME}' initialized successfully")
    print("Tables created:")
    print("- users: Store user information and session data")
    print("- messages: Store chat messages")
    print("- chat_rooms: Store room configuration")
    print("- user_sessions: Track user session history")

def cleanup_old_data(days_old=7):
    conn = get_db_connection()
    
    conn.execute('''
        DELETE FROM messages 
        WHERE timestamp < datetime('now', '-{} days')
    '''.format(days_old))
    
    conn.execute('''
        DELETE FROM users 
        WHERE is_active = 0 AND last_active < datetime('now', '-{} days')
    '''.format(days_old))
    
    conn.execute('''
        DELETE FROM user_sessions 
        WHERE session_start < datetime('now', '-{} days')
    '''.format(days_old))
    
    conn.commit()
    deleted_rows = conn.total_changes
    conn.close()
    
    return deleted_rows

def get_stats():
    conn = get_db_connection()
    
    stats = {}
    
    stats['total_users'] = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
    stats['active_users'] = conn.execute('SELECT COUNT(*) FROM users WHERE is_active = 1').fetchone()[0]
    stats['total_messages'] = conn.execute('SELECT COUNT(*) FROM messages').fetchone()[0]
    
    recent_messages = conn.execute('''
        SELECT COUNT(*) FROM messages 
        WHERE timestamp > datetime('now', '-24 hours')
    ''').fetchone()[0]
    stats['messages_last_24h'] = recent_messages
    
    avg_session = conn.execute('''
        SELECT AVG(duration_minutes) FROM user_sessions 
        WHERE duration_minutes IS NOT NULL
    ''').fetchone()[0]
    stats['avg_session_minutes'] = round(avg_session, 2) if avg_session else 0
    
    conn.close()
    return stats

def reset_database():
    if os.path.exists(DATABASE_NAME):
        os.remove(DATABASE_NAME)
        print(f"Removed existing database: {DATABASE_NAME}")
    
    init_db()
    print("Database reset completed")

def backup_database(backup_path=None):
    if not backup_path:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_path = f"backup_{DATABASE_NAME}_{timestamp}"
    
    if os.path.exists(DATABASE_NAME):
        import shutil
        shutil.copy2(DATABASE_NAME, backup_path)
        print(f"Database backed up to: {backup_path}")
        return backup_path
    else:
        print(f"Database {DATABASE_NAME} not found")
        return None

def test_database():
    try:
        conn = get_db_connection()
        
        tables = conn.execute('''
            SELECT name FROM sqlite_master 
            WHERE type='table' AND name NOT LIKE 'sqlite_%'
        ''').fetchall()
        
        print("Database connection successful!")
        print(f"Found tables: {[table[0] for table in tables]}")
        
        for table in tables:
            count = conn.execute(f'SELECT COUNT(*) FROM {table[0]}').fetchone()[0]
            print(f"- {table[0]}: {count} records")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"Database test failed: {e}")
        return False

if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'init':
            init_db()
        elif command == 'reset':
            reset_database()
        elif command == 'cleanup':
            days = int(sys.argv[2]) if len(sys.argv) > 2 else 7
            deleted = cleanup_old_data(days)
            print(f"Cleaned up {deleted} old records")
        elif command == 'stats':
            stats = get_stats()
            print("Database Statistics:")
            for key, value in stats.items():
                print(f"  {key.replace('_', ' ').title()}: {value}")
        elif command == 'backup':
            backup_path = sys.argv[2] if len(sys.argv) > 2 else None
            backup_database(backup_path)
        elif command == 'test':
            test_database()
        else:
            print("Available commands: init, reset, cleanup [days], stats, backup [path], test")
    else:
        print("Initializing database...")
        init_db()
        print("Testing database connection...")
        test_database()