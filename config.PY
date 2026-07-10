# ---------------------------------------------------------------------------
# FILL IN YOUR OWN DATABASE DETAILS BELOW.
# This is the ONLY file you need to edit before running the project.
# ---------------------------------------------------------------------------

# ---- MySQL connection details ----
# These must match a MySQL server running on your machine (e.g. via XAMPP,
# MySQL Workbench, or a local install). The "database" name will be
# created automatically if it doesn't already exist.
MYSQL_CONFIG = {
    "host": "localhost",
    "port": 3306,
    "user": "root",              # <-- your MySQL username
    "password": "Keshav123***",  # <-- your MySQL password
    "database": "auth_db",       # <-- database name (auto-created if missing)
}

# ---- MongoDB connection details ----
# If MongoDB is running locally with default settings, the URI below
# usually works as-is. If you're using MongoDB Atlas (cloud), replace
# the uri with your Atlas connection string instead.
MONGO_CONFIG = {
    "uri": "mongodb://localhost:27017",
    "database": "auth_db",       # <-- database name (auto-created if missing)
}

# ---- JWT settings ----
SECRET_KEY = "CHANGE_THIS_TO_A_LONG_RANDOM_SECRET_KEY"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30