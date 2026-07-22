from app.repositories.base_repository import BaseRepository


class BrandRepository(BaseRepository):
    def __init__(self):
        super().__init__("brands", ["name", "description"])

    def search_admin(self, q: str = None, offset: int = 0, limit: int = None) -> list:
        cursor = self._conn.cursor()
        base = "SELECT * FROM brands"
        wheres = []
        params: list = []

        if q and q.strip():
            wheres.append("(name LIKE ? OR description LIKE ?)")
            pattern = f"%{q.strip()}%"
            params.extend([pattern, pattern])

        query = base
        if wheres:
            query += " WHERE " + " AND ".join(wheres)

        query += " ORDER BY id DESC"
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
        return [dict(row) for row in rows]

    def count_search_admin(self, q: str = None) -> int:
        cursor = self._conn.cursor()
        base = "SELECT COUNT(*) AS total FROM brands"
        wheres = []
        params: list = []

        if q and q.strip():
            wheres.append("(name LIKE ? OR description LIKE ?)")
            pattern = f"%{q.strip()}%"
            params.extend([pattern, pattern])

        query = base
        if wheres:
            query += " WHERE " + " AND ".join(wheres)

        cursor.execute(query, tuple(params))
        row = cursor.fetchone()
        return int(row["total"]) if row else 0
