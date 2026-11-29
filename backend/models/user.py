from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db


class User:
    def __init__(self, id, username, email, password_hash, role, created_at, updated_at):
        self.id = id
        self.username = username
        self.email = email
        self.password_hash = password_hash
        self.role = role
        self.created_at = created_at
        self.updated_at = updated_at

    # ------------------------------------------------------------------
    # Class methods (factory / queries)
    # ------------------------------------------------------------------

    @classmethod
    def create(cls, username: str, email: str, password: str, role: str = "user"):
        pw_hash = generate_password_hash(password)
        conn = get_db()
        try:
            cur = conn.execute(
                "INSERT INTO users (username, email, password_hash, role) VALUES (?, ?, ?, ?)",
                (username, email, pw_hash, role),
            )
            conn.commit()
            return cls.get_by_id(cur.lastrowid)
        finally:
            conn.close()

    @classmethod
    def get_by_id(cls, user_id: int):
        conn = get_db()
        try:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            return cls._from_row(row) if row else None
        finally:
            conn.close()

    @classmethod
    def get_by_username(cls, username: str):
        conn = get_db()
        try:
            row = conn.execute(
                "SELECT * FROM users WHERE username = ?", (username,)
            ).fetchone()
            return cls._from_row(row) if row else None
        finally:
            conn.close()

    @classmethod
    def get_by_email(cls, email: str):
        conn = get_db()
        try:
            row = conn.execute(
                "SELECT * FROM users WHERE email = ?", (email,)
            ).fetchone()
            return cls._from_row(row) if row else None
        finally:
            conn.close()

    @classmethod
    def _from_row(cls, row):
        return cls(
            id=row["id"],
            username=row["username"],
            email=row["email"],
            password_hash=row["password_hash"],
            role=row["role"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    # ------------------------------------------------------------------
    # Instance methods
    # ------------------------------------------------------------------

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
        }
