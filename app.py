import os
from pathlib import Path
from typing import List, Dict, Any

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
import mariadb

BASE_DIR = Path(__file__).parent.resolve()
load_dotenv(BASE_DIR / ".env")

app = Flask(__name__, static_folder=str(BASE_DIR), static_url_path="")
CORS(app)


def get_db_config() -> Dict[str, Any]:
    return {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "it1"),
        "autocommit": True,
    }


def get_pool() -> mariadb.ConnectionPool:
    config = get_db_config()
    return mariadb.ConnectionPool(
        pool_name="neon_pool",
        pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
        **config,
    )


POOL = get_pool()
TABLE_NAME = os.getenv("DB_TABLE", "neon_users")


def ensure_table_exists() -> None:
    conn = None
    try:
        conn = POOL.get_connection()
        cur = conn.cursor()
        cur.execute(
            f"""
            CREATE TABLE IF NOT EXISTS {TABLE_NAME} (
                id INT AUTO_INCREMENT PRIMARY KEY,
                username VARCHAR(64) NOT NULL UNIQUE,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            """
        )
    finally:
        if conn:
            conn.close()


def fetch_users() -> List[Dict[str, Any]]:
    conn = None
    try:
        conn = POOL.get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute(
            f"SELECT id, username, created_at FROM {TABLE_NAME} ORDER BY username ASC"
        )
        rows = cur.fetchall()
        return rows or []
    finally:
        if conn:
            conn.close()


def username_exists(username: str) -> bool:
    conn = None
    try:
        conn = POOL.get_connection()
        cur = conn.cursor()
        cur.execute(
            f"SELECT 1 FROM {TABLE_NAME} WHERE LOWER(username) = LOWER(?) LIMIT 1",
            (username,),
        )
        return cur.fetchone() is not None
    finally:
        if conn:
            conn.close()


def insert_user(username: str) -> Dict[str, Any]:
    conn = None
    try:
        conn = POOL.get_connection()
        cur = conn.cursor()
        cur.execute(
            f"INSERT INTO {TABLE_NAME} (username) VALUES (?)",
            (username,),
        )
        new_id = cur.lastrowid
        return {"id": new_id, "username": username}
    finally:
        if conn:
            conn.close()


@app.route("/")
def root() -> Any:
    return send_from_directory(app.static_folder, "index.html")


@app.route("/api/health")
def health() -> Any:
    conn = None
    try:
        conn = POOL.get_connection()
        conn.ping()
        return jsonify({"status": "ok"})
    except mariadb.Error as err:
        return jsonify({"status": "error", "message": str(err)}), 500
    finally:
        if conn:
            conn.close()


@app.route("/api/users", methods=["GET"])
def list_users() -> Any:
    try:
        return jsonify(fetch_users())
    except mariadb.Error as err:
        return jsonify({"message": "Unable to fetch users", "error": str(err)}), 500


@app.route("/api/users", methods=["POST"])
def create_user() -> Any:
    payload = request.get_json(silent=True) or {}
    username = (payload.get("username") or "").strip()
    if not username:
        return jsonify({"message": "Username is required"}), 400

    try:
        if username_exists(username):
            return jsonify({"message": "Username already exists"}), 409
        created = insert_user(username)
        return jsonify(created), 201
    except mariadb.Error as err:
        return jsonify({"message": "Unable to add user", "error": str(err)}), 500


if __name__ == "__main__":
    ensure_table_exists()
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=True)

