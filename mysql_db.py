import mysql.connector
from config import MYSQL_CONFIG


def _create_database_if_missing():
    """Connects WITHOUT selecting a database, then creates it if needed.
    This runs once at startup so you don't have to manually create the
    database yourself in MySQL Workbench first."""
    conn = mysql.connector.connect(
        host=MYSQL_CONFIG["host"],
        port=MYSQL_CONFIG["port"],
        user=MYSQL_CONFIG["user"],
        password=MYSQL_CONFIG["password"],
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_CONFIG['database']}")
    conn.commit()
    cursor.close()
    conn.close()


def get_mysql_connection():
    """Opens a fresh connection to the actual database (used per-request)."""
    return mysql.connector.connect(
        host=MYSQL_CONFIG["host"],
        port=MYSQL_CONFIG["port"],
        user=MYSQL_CONFIG["user"],
        password=MYSQL_CONFIG["password"],
        database=MYSQL_CONFIG["database"],
    )


def init_mysql():
    """Creates the database (if missing) and the users table (if missing).
    Called once when the FastAPI app starts up."""
    _create_database_if_missing()

    conn = get_mysql_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            email VARCHAR(100) UNIQUE NOT NULL,
            hashed_password VARCHAR(255) NOT NULL
        )
        """
    )
    conn.commit()
    cursor.close()
    conn.close()


def mysql_find_user_by_username(username: str):
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user


def mysql_user_exists(username: str, email: str) -> bool:
    conn = get_mysql_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT * FROM users WHERE username = %s OR email = %s", (username, email)
    )
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user is not None


def mysql_insert_user(username: str, email: str, hashed_password: str) -> int:
    conn = get_mysql_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO users (username, email, hashed_password) VALUES (%s, %s, %s)",
        (username, email, hashed_password),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return new_id