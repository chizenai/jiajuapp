import os
import sqlite3
from typing import List, Optional, Tuple, Any
from datetime import datetime
from config import DB_PATH


class Database:
    def __init__(self, db_path: str = DB_PATH):
        self.db_path = db_path
        self._ensure_data_directory()
        self._init_database()

    def _ensure_data_directory(self):
        dir_path = os.path.dirname(self.db_path)
        if dir_path and not os.path.exists(dir_path):
            os.makedirs(dir_path)

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_database(self):
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT,
                category TEXT,
                image BLOB,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_name ON items(name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_category ON items(category)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_location ON items(location)')
        conn.commit()
        conn.close()

    def add_item(self, name: str, location: str, description: str = "", 
                 category: str = "", image: bytes = None) -> int:
        now = datetime.now().isoformat()
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO items (name, location, description, category, image, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, location, description, category, image, now, now))
        item_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return item_id

    def update_item(self, item_id: int, name: str = None, location: str = None,
                    description: str = None, category: str = None, image: bytes = None) -> bool:
        updates = []
        values = []
        if name is not None:
            updates.append("name = ?")
            values.append(name)
        if location is not None:
            updates.append("location = ?")
            values.append(location)
        if description is not None:
            updates.append("description = ?")
            values.append(description)
        if category is not None:
            updates.append("category = ?")
            values.append(category)
        if image is not None:
            updates.append("image = ?")
            values.append(image)
        
        if not updates:
            return False
        
        updates.append("updated_at = ?")
        values.append(datetime.now().isoformat())
        values.append(item_id)
        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute(f"UPDATE items SET {', '.join(updates)} WHERE id = ?", values)
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0

    def delete_item(self, item_id: int) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0

    def get_item(self, item_id: int) -> Optional[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_all_items(self) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items ORDER BY created_at DESC")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def search_items(self, keyword: str) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        search_pattern = f"%{keyword}%"
        cursor.execute('''
            SELECT * FROM items 
            WHERE name LIKE ? OR location LIKE ? OR description LIKE ? OR category LIKE ?
            ORDER BY created_at DESC
        ''', (search_pattern, search_pattern, search_pattern, search_pattern))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_categories(self) -> List[str]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM items WHERE category IS NOT NULL AND category != '' ORDER BY category")
        rows = cursor.fetchall()
        conn.close()
        return [row[0] for row in rows]

    def get_locations(self) -> List[str]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT location FROM items WHERE location IS NOT NULL AND location != '' ORDER BY location")
        rows = cursor.fetchall()
        conn.close()
        return [row[0] for row in rows]

    def get_items_by_category(self, category: str) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items WHERE category = ? ORDER BY created_at DESC", (category,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_items_by_location(self, location: str) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM items WHERE location = ? ORDER BY created_at DESC", (location,))
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]
