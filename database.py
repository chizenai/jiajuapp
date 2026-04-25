import os
import sqlite3
from typing import List, Optional, Tuple, Any
from datetime import datetime
from config import DB_PATH


DEFAULT_CATEGORIES = [
    "电子产品",
    "衣物",
    "厨房用品",
    "文具",
    "工具",
    "药品",
    "文件",
    "运动器材",
    "玩具",
    "书籍",
    "装饰品",
    "其他"
]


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
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                sort_order INTEGER DEFAULT 0,
                created_at TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                location TEXT NOT NULL,
                description TEXT,
                category_id INTEGER,
                image BLOB,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (category_id) REFERENCES categories(id)
            )
        ''')
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_name ON items(name)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_category ON items(category_id)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_items_location ON items(location)')
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_categories_name ON categories(name)')
        
        cursor.execute("SELECT COUNT(*) FROM categories")
        count = cursor.fetchone()[0]
        if count == 0:
            now = datetime.now().isoformat()
            for i, name in enumerate(DEFAULT_CATEGORIES):
                cursor.execute(
                    "INSERT INTO categories (name, sort_order, created_at) VALUES (?, ?, ?)",
                    (name, i, now)
                )
        
        conn.commit()
        conn.close()

    def add_category(self, name: str) -> int:
        name = name.strip()
        if not name:
            raise ValueError("分类名称不能为空")
        
        now = datetime.now().isoformat()
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("SELECT MAX(sort_order) FROM categories")
            max_order = cursor.fetchone()[0] or 0
            
            cursor.execute(
                "INSERT INTO categories (name, sort_order, created_at) VALUES (?, ?, ?)",
                (name, max_order + 1, now)
            )
            category_id = cursor.lastrowid
            conn.commit()
            return category_id
        except sqlite3.IntegrityError:
            raise ValueError(f"分类名称 '{name}' 已存在")
        finally:
            conn.close()

    def update_category(self, category_id: int, new_name: str) -> bool:
        new_name = new_name.strip()
        if not new_name:
            raise ValueError("分类名称不能为空")
        
        conn = self._get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                "UPDATE categories SET name = ? WHERE id = ?",
                (new_name, category_id)
            )
            affected = cursor.rowcount
            conn.commit()
            return affected > 0
        except sqlite3.IntegrityError:
            raise ValueError(f"分类名称 '{new_name}' 已存在")
        finally:
            conn.close()

    def delete_category(self, category_id: int) -> bool:
        conn = self._get_connection()
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE items SET category_id = NULL WHERE category_id = ?",
            (category_id,)
        )
        
        cursor.execute("DELETE FROM categories WHERE id = ?", (category_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        return affected > 0

    def get_categories(self) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories ORDER BY sort_order, id")
        rows = cursor.fetchall()
        conn.close()
        return [dict(row) for row in rows]

    def get_category_names(self) -> List[str]:
        categories = self.get_categories()
        return [cat["name"] for cat in categories]

    def get_category_by_name(self, name: str) -> Optional[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE name = ?", (name,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def get_category_by_id(self, category_id: int) -> Optional[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM categories WHERE id = ?", (category_id,))
        row = cursor.fetchone()
        conn.close()
        return dict(row) if row else None

    def add_item(self, name: str, location: str, description: str = "", 
                 category: str = "", image: bytes = None) -> int:
        now = datetime.now().isoformat()
        
        category_id = None
        if category:
            cat = self.get_category_by_name(category)
            if cat:
                category_id = cat["id"]
        
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO items (name, location, description, category_id, image, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (name, location, description, category_id, image, now, now))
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
            if category:
                cat = self.get_category_by_name(category)
                category_id = cat["id"] if cat else None
            else:
                category_id = None
            updates.append("category_id = ?")
            values.append(category_id)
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
        cursor.execute('''
            SELECT items.*, categories.name as category_name 
            FROM items 
            LEFT JOIN categories ON items.category_id = categories.id
            WHERE items.id = ?
        ''', (item_id,))
        row = cursor.fetchone()
        conn.close()
        if row:
            result = dict(row)
            result["category"] = result.get("category_name", "")
            return result
        return None

    def get_all_items(self) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT items.*, categories.name as category_name 
            FROM items 
            LEFT JOIN categories ON items.category_id = categories.id
            ORDER BY items.created_at DESC
        ''')
        rows = cursor.fetchall()
        conn.close()
        results = []
        for row in rows:
            result = dict(row)
            result["category"] = result.get("category_name", "")
            results.append(result)
        return results

    def search_items(self, keyword: str) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        search_pattern = f"%{keyword}%"
        cursor.execute('''
            SELECT items.*, categories.name as category_name 
            FROM items 
            LEFT JOIN categories ON items.category_id = categories.id
            WHERE items.name LIKE ? 
               OR items.location LIKE ? 
               OR items.description LIKE ? 
               OR categories.name LIKE ?
            ORDER BY items.created_at DESC
        ''', (search_pattern, search_pattern, search_pattern, search_pattern))
        rows = cursor.fetchall()
        conn.close()
        results = []
        for row in rows:
            result = dict(row)
            result["category"] = result.get("category_name", "")
            results.append(result)
        return results

    def get_locations(self) -> List[str]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT location FROM items WHERE location IS NOT NULL AND location != '' ORDER BY location")
        rows = cursor.fetchall()
        conn.close()
        return [row[0] for row in rows]

    def get_items_by_category(self, category_name: str) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT items.*, categories.name as category_name 
            FROM items 
            LEFT JOIN categories ON items.category_id = categories.id
            WHERE categories.name = ?
            ORDER BY items.created_at DESC
        ''', (category_name,))
        rows = cursor.fetchall()
        conn.close()
        results = []
        for row in rows:
            result = dict(row)
            result["category"] = result.get("category_name", "")
            results.append(result)
        return results

    def get_items_by_location(self, location: str) -> List[dict]:
        conn = self._get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT items.*, categories.name as category_name 
            FROM items 
            LEFT JOIN categories ON items.category_id = categories.id
            WHERE items.location = ?
            ORDER BY items.created_at DESC
        ''', (location,))
        rows = cursor.fetchall()
        conn.close()
        results = []
        for row in rows:
            result = dict(row)
            result["category"] = result.get("category_name", "")
            results.append(result)
        return results
