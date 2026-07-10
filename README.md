# USER-AUTHENTICATION

# FastAPI Auth — MySQL + MongoDB Dual Storage

Register, Login, Logout — but registration writes the **same user data to
both MySQL and MongoDB** at once, so you have two live databases to show
your teacher.

## Files
| File | Purpose |
|---|---|
| `config.py` | **Edit this first.** Your MySQL and MongoDB connection details go here. |
| `mysql_db.py` | Connects to MySQL, creates the database/table, and reads/writes user rows. |
| `mongo_db.py` | Connects to MongoDB, and reads/writes user documents + blacklisted tokens. |
| `auth.py` | Password hashing (bcrypt) + JWT creation/verification. |
| `schemas.py` | Defines the shape of valid request/response data. |
| `main.py` | The 3 API endpoints, wiring MySQL + MongoDB + auth together. |
| `requirements.txt` | Libraries to install. |

## 1. Prerequisites

You need both databases actually **running** on your machine before starting the API:

- **MySQL**: install MySQL Server (or use XAMPP/WAMP which bundles it), and make sure it's running — check with MySQL Workbench or `mysql -u root -p` in a terminal.
- **MongoDB**: install MongoDB Community Server, and make sure the `mongod` service is running (or use a free MongoDB Atlas cloud cluster instead).

You do **not** need to manually create tables or collections — the code creates the MySQL database + `users` table automatically on startup, and MongoDB creates collections automatically the first time data is inserted.

## 2. Configure your credentials

Open `config.py` and fill in your own values:

```python
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your_password_here",   # <-- change this
    "database": "auth_db",
}

MONGO_CONFIG = {
    "uri": "mongodb://localhost:27017",  # <-- change if using Atlas
    "database": "auth_db",
}
```

This is the **only file you need to edit**.

## 3. Run it in VS Code

```
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload
```

If it starts without errors, both databases connected successfully. Visit `http://127.0.0.1:8000/docs` to see the interactive test page.

**Common startup errors:**
- `Access denied for user 'root'@'localhost'` → wrong MySQL password in `config.py`.
- `ServerSelectionTimeoutError` → MongoDB isn't running, or the URI is wrong.

## 4. Test in Postman

### a) Register — writes to BOTH databases
- `POST http://127.0.0.1:8000/register`
- Body → raw → JSON:
  ```json
  {
    "username": "john",
    "email": "john@example.com",
    "password": "mypassword123"
  }
  ```
- Expected: `201 Created` with the new user's `id`, `username`, `email`.

**Proof it hit both databases:**
- In MySQL Workbench: `SELECT * FROM auth_db.users;` → you'll see the row.
- In MongoDB Compass (or `mongosh`): `db.users.find()` inside the `auth_db` database → you'll see the same user as a document, with a `mysql_id` field linking it back to the MySQL row.

### b) Log in
- `POST http://127.0.0.1:8000/login`
- Body → **x-www-form-urlencoded**:
  | Key | Value |
  |---|---|
  | username | john |
  | password | mypassword123 |
- Expected: a JSON object with `access_token` and `token_type`. Copy the token.

### c) Access a protected route (optional, proves the token works)
- `GET http://127.0.0.1:8000/me`
- Authorization tab → Bearer Token → paste the `access_token`.
- Expected: your user's id, username, email pulled from MySQL.

### d) Log out
- `POST http://127.0.0.1:8000/logout`
- Authorization tab → Bearer Token → same token.
- Expected: `{ "message": "User 'john' logged out successfully" }`
- Try step (c) again with that same token → now `401 Unauthorized`, because the token was inserted into MongoDB's `blacklisted_tokens` collection.

## How the dual-database write works (for your teacher)

Registration is a **two-step write**, both happening inside the same `/register` function in `main.py`:

1. `mysql_insert_user(...)` — inserts the row into MySQL first, and MySQL hands back an auto-increment `id`.
2. `mongo_insert_user(mysql_id, ...)` — inserts a matching document into MongoDB, storing that same `mysql_id` inside it, so the two records can always be traced back to each other.

**Why MySQL is used for login and MongoDB is used for the blacklist:**
- MySQL is relational and enforces `UNIQUE` constraints on username/email at the database level — a natural fit for structured user records that need integrity guarantees.
- MongoDB is schema-less and great for something like the token blacklist, where documents are simple and disposable (a token gets inserted on logout and never queried by anything except "does this exact token exist").

This is also a good real-world talking point: many production systems really do use different databases for different jobs (this is sometimes called "polyglot persistence") rather than forcing everything into one.
