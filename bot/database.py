# bot/database.py
import sqlite3
from typing import Optional, Dict, Any
import secrets
from config import settings


class Database:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.DATABASE_PATH
        self.init_db()

    def init_db(self):
        """Ma'lumotlar bazasini yaratish va jadvallarni sozlash"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    is_premium BOOLEAN DEFAULT FALSE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS links (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    link_code TEXT UNIQUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """
            )

            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sender_id INTEGER,
                    receiver_id INTEGER,
                    link_code TEXT,
                    message_text TEXT,
                    is_anonymous BOOLEAN DEFAULT TRUE,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (sender_id) REFERENCES users (user_id),
                    FOREIGN KEY (receiver_id) REFERENCES users (user_id)
                )
            """
            )

            conn.commit()

    def add_or_update_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None) -> None:
        """Foydalanuvchini qo'shish yoki yangilash"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO users 
                (user_id, username, first_name, last_name, is_premium)
                VALUES (?, ?, ?, ?, 
                    COALESCE((SELECT is_premium FROM users WHERE user_id = ?), FALSE))
            """,
                (user_id, username, first_name, last_name, user_id),
            )
            conn.commit()

    def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Foydalanuvchi ma'lumotlarini olish"""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    def set_premium_status(self, user_id: int, is_premium: bool) -> None:
        """Premium statusini o'rnatish"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute("UPDATE users SET is_premium = ? WHERE user_id = ?", (is_premium, user_id))
            conn.commit()

    def generate_link(self, user_id: int) -> str:
        """Linkni olish yoki yangi yaratish"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()

            # Avval mavjud linkni tekshirish
            cursor.execute("SELECT link_code FROM links WHERE user_id = ?", (user_id,))
            row = cursor.fetchone()

            if row:
                # Agar bor bo‘lsa – o‘sha linkni qaytarish
                return row[0]

            # Aks holda yangi link yaratish
            link_code = secrets.token_urlsafe(16)
            cursor.execute("INSERT INTO links (user_id, link_code) VALUES (?, ?)", (user_id, link_code))
            conn.commit()
            return link_code

    def get_link_owner(self, link_code: str) -> Optional[int]:
        """Link egasini topish"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute("SELECT user_id FROM links WHERE link_code = ?", (link_code,))
            row = cursor.fetchone()
            return row[0] if row else None

    def save_message(self, sender_id: int, receiver_id: int, link_code: str, message_text: str, is_anonymous: bool = True) -> None:
        """Xabarni saqlash"""
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                """
                INSERT INTO messages 
                (sender_id, receiver_id, link_code, message_text, is_anonymous)
                VALUES (?, ?, ?, ?, ?)
            """,
                (sender_id, receiver_id, link_code, message_text, is_anonymous),
            )
            conn.commit()


def init_db():
    """Ma'lumotlar bazasini ishga tushirish"""
    db = Database()
    return db
