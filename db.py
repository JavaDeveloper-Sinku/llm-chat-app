import sqlite3

DB_FILE = "chat.db"


def get_conn():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row            # rows ko dict jaisa use kar sako
    conn.execute("PRAGMA foreign_keys = ON")  # SQLite mein ye manually ON karna padta hai
    return conn


def init_db():
    """Tables banao (agar pehle se nahi hain)."""
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS chats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (chat_id) REFERENCES chats(id) ON DELETE CASCADE
            );
        """)


def create_chat(title="New Chat"):
    with get_conn() as conn:
        cur = conn.execute("INSERT INTO chats (title) VALUES (?)", (title,))
        return cur.lastrowid


def list_chats():
    with get_conn() as conn:
        return conn.execute(
            "SELECT id, title FROM chats ORDER BY id DESC"
        ).fetchall()


def get_messages(chat_id):
    with get_conn() as conn:
        rows = conn.execute(
            "SELECT role, content FROM messages WHERE chat_id = ? ORDER BY id",
            (chat_id,),
        ).fetchall()
    return [{"role": r["role"], "content": r["content"]} for r in rows]


def add_message_pair(chat_id, user_text, assistant_text):
    """User + assistant dono ek saath save (ek transaction mein)."""
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO messages (chat_id, role, content) VALUES (?, 'user', ?)",
            (chat_id, user_text),
        )
        conn.execute(
            "INSERT INTO messages (chat_id, role, content) VALUES (?, 'assistant', ?)",
            (chat_id, assistant_text),
        )


def rename_chat(chat_id, title):
    with get_conn() as conn:
        conn.execute("UPDATE chats SET title = ? WHERE id = ?", (title, chat_id))


def delete_chat(chat_id):
    with get_conn() as conn:
        conn.execute("DELETE FROM chats WHERE id = ?", (chat_id,))