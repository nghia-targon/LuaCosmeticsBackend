from dataclasses import dataclass


@dataclass
class User:
    id: int
    name: str
    username: str
    password: str
    is_admin: int = 0
    created_at: str | None = None
