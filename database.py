import sqlite3
from pathlib import Path

from config import DATABASE_PATH

Path("data").mkdir(exist_ok=True)

class Database:

    def __init__(self):
        self.db_path = DATABASE_PATH

    def connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize(self):

        with self.connect() as conn:

            with open("schema.sql", "r", encoding="utf-8") as f:
                conn.executescript(f.read())

            conn.commit()

    def get_user(self, user_id):

        with self.connect() as conn:

            cur = conn.execute(
                "SELECT * FROM users WHERE user_id=?",
                (user_id,)
            )

            return cur.fetchone()

    def create_user(
            self,
            user_id,
            username,
            first_name
    ):

        with self.connect() as conn:

            conn.execute(
                """
                INSERT INTO users
                (
                    user_id,
                    username,
                    first_name
                )
                VALUES (?, ?, ?)
                """,
                (
                    user_id,
                    username,
                    first_name
                )
            )

            conn.commit()

    def ensure_user(
            self,
            user_id,
            username,
            first_name
    ):

        user = self.get_user(user_id)

        if not user:

            self.create_user(
                user_id,
                username,
                first_name
            )

            user = self.get_user(user_id)

        else:

            with self.connect() as conn:

                conn.execute(
                    """
                    UPDATE users
                    SET username=?,
                        first_name=?
                    WHERE user_id=?
                    """,
                    (
                        username,
                        first_name,
                        user_id
                    )
                )

                conn.commit()

            user = self.get_user(user_id)

        return user

    def update_balance(
            self,
            user_id,
            amount
    ):

        with self.connect() as conn:

            conn.execute(
                """
                UPDATE users
                SET balance = balance + ?
                WHERE user_id=?
                """,
                (
                    amount,
                    user_id
                )
            )

            conn.commit()

    def get_top_users(self, limit=10):

        with self.connect() as conn:

            cur = conn.execute(
                """
                SELECT *
                FROM users
                ORDER BY balance DESC
                LIMIT ?
                """,
                (limit,)
            )

            return cur.fetchall()

    def buy_pack(
            self,
            user_id,
            cigarette_type,
            count,
            price
    ):

        with self.connect() as conn:

            conn.execute(
                """
                UPDATE users
                SET cigarette_type=?,
                    cigarettes_remaining=?,
                    balance=balance-?
                WHERE user_id=?
                """,
                (
                    cigarette_type,
                    count,
                    price,
                    user_id
                )
            )

            conn.execute(
                """
                INSERT INTO transactions
                (
                    user_id,
                    amount,
                    type,
                    description
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    user_id,
                    -price,
                    "buy",
                    cigarette_type
                )
            )

            conn.commit()

    def smoke_one(self, user_id):

        with self.connect() as conn:

            conn.execute(
                """
                UPDATE users
                SET cigarettes_remaining =
                    cigarettes_remaining - 1,
                    total_smoked =
                    total_smoked + 1
                WHERE user_id=?
                """,
                (user_id,)
            )

            conn.commit()

    def remove_pack(self, user_id):

        with self.connect() as conn:

            conn.execute(
                """
                UPDATE users
                SET cigarette_type=NULL,
                    cigarettes_remaining=0
                WHERE user_id=?
                """,
                (user_id,)
            )

            conn.commit()

    def log_smoke(
            self,
            user_id,
            cigarette_type
    ):

        with self.connect() as conn:

            conn.execute(
                """
                INSERT INTO smoking_logs
                (
                    user_id,
                    cigarette_type
                )
                VALUES (?, ?)
                """,
                (
                    user_id,
                    cigarette_type
                )
            )

            conn.commit()