# Neon Sign-In Wall

Neon-styled frontend backed by a Python (Flask) API that stores members in a MariaDB database named `it1`.

## Prerequisites

- Python 3.10+ installed and on your PATH
- MariaDB running locally with a database called `it1`
  ```sql
  CREATE DATABASE IF NOT EXISTS it1;
  ```

## Configuration

Create a `.env` file in this folder (same directory as `app.py`):

```
PORT=5000
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=it1
DB_TABLE=neon_users
DB_POOL_SIZE=5
```

## Install & Run

```bash
cd "C:\Users\BilalDriss-RaaSGmbH\Desktop\it 1"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Open the UI at `http://localhost:5000` (Flask serves `index.html` directly).

## API

- `GET /api/users` – list all usernames (sorted)
- `POST /api/users` – body `{ "username": "name" }`, enforces case-insensitive uniqueness
- `GET /api/health` – verifies DB connectivity

