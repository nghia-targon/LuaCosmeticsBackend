from typing import List, Optional

from app.db import get_connection
from app.models.user_model import User


class UserRepository:
    def __init__(self):
        self._conn = get_connection()

    def add(self, user: User) -> User:
        cursor = self._conn.cursor()
        cursor.execute(
            "INSERT INTO users (name, username, password, is_admin) VALUES (?, ?, ?, ?)",
            (user.name, user.username, user.password, user.is_admin),
        )
        self._conn.commit()
        new_id = cursor.lastrowid
        return self.get(new_id)

    def get_by_username(self, username: str) -> Optional[User]:
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT id, name, username, password, is_admin, created_at FROM users WHERE username = ?",
            (username,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return User(
            id=row["id"],
            name=row["name"],
            username=row["username"],
            password=row["password"],
            is_admin=row["is_admin"],
            created_at=row["created_at"],
        )

    def list(self, offset: int = 0, limit: Optional[int] = None) -> List[User]:
        cursor = self._conn.cursor()
        query = "SELECT id, name, username, password, is_admin, created_at FROM users"
        params: List[Optional[int]] = []
        if limit is not None:
            query += " LIMIT ?"
            params.append(limit)
            if offset:
                query += " OFFSET ?"
                params.append(offset)
        elif offset:
            query += " LIMIT -1 OFFSET ?"
            params.append(offset)
        cursor.execute(query, tuple(params))
        rows = cursor.fetchall()
        return [
            User(
                id=row["id"],
                name=row["name"],
                username=row["username"],
                password=row["password"],
                is_admin=row["is_admin"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def count(self) -> int:
        cursor = self._conn.cursor()
        cursor.execute("SELECT COUNT(*) AS total FROM users")
        row = cursor.fetchone()
        return int(row["total"]) if row else 0

    def get(self, user_id: int) -> Optional[User]:
        cursor = self._conn.cursor()
        cursor.execute(
            "SELECT id, name, username, password, is_admin, created_at FROM users WHERE id = ?",
            (user_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return User(
            id=row["id"],
            name=row["name"],
            username=row["username"],
            password=row["password"],
            is_admin=row["is_admin"],
            created_at=row["created_at"],
        )

    def update(self, user_id: int, data: dict) -> Optional[User]:
        if not data:
            return self.get(user_id)
        assignments = ", ".join([f"{key} = ?" for key in data.keys()])
        values = list(data.values()) + [user_id]
        cursor = self._conn.cursor()
        cursor.execute(
            f"UPDATE users SET {assignments} WHERE id = ?",
            values,
        )
        self._conn.commit()
        return self.get(user_id)

    def delete(self, user_id: int) -> bool:
        cursor = self._conn.cursor()
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        self._conn.commit()
        return cursor.rowcount > 0
