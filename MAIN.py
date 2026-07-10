from contextlib import asynccontextmanager  # <-- 1. ADD THIS IMPORT
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm

import auth 
import schemas
from mysql_db import init_mysql, mysql_user_exists, mysql_insert_user, mysql_find_user_by_username
from mongo_db import mongo_insert_user, mongo_blacklist_token
if __name__ == "__main__":
    import uvicorn
    uvicorn.run("MAIN:app", host="127.0.0.1", port=8000, reload=True)

# 2. ADD THE LIFESPAN FUNCTION HERE
@asynccontextmanager
async def lifespan(app: FastAPI):
    # This runs BEFORE the application starts up
    # Creates the MySQL database + users table automatically if they don't exist yet.
    init_mysql()
    yield
    # Code here runs when the application is shutting down (optional)
    pass


# 3. PASS THE LIFESPAN TO THE FASTAPI INSTANCE HERE
app = FastAPI(
    title="FastAPI Auth with MySQL + MongoDB Dual Storage",
    lifespan=lifespan
)


@app.get("/")
def root():
    return {"message": "Auth API running. New users are saved to BOTH MySQL and MongoDB."}


# ---------------------------------------------------------------------------
# 1. REGISTER — collects username/email/password from the user, then writes
#    the SAME user record into BOTH MySQL and MongoDB.
# ---------------------------------------------------------------------------
@app.post("/register", response_model=schemas.UserOut, status_code=status.HTTP_201_CREATED)
def register(user: schemas.UserCreate):
    # Check for duplicates in MySQL (the source of truth for logins)
    if mysql_user_exists(user.username, user.email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username or email already registered",
        )

    hashed_password = auth.hash_password(user.password)

    # Step 1: Insert into MySQL, get back the new auto-increment id
    mysql_id = mysql_insert_user(user.username, user.email, hashed_password)

    # Step 2: Insert the SAME data into MongoDB, linked via mysql_id
    mongo_insert_user(mysql_id, user.username, user.email, hashed_password)

    return {"id": mysql_id, "username": user.username, "email": user.email}


# ---------------------------------------------------------------------------
# 2. LOGIN — verifies credentials against MySQL and issues a JWT.
# ---------------------------------------------------------------------------
@app.post("/login", response_model=schemas.Token)
def login(form_data: OAuth2PasswordRequestForm = Depends()):
    user = mysql_find_user_by_username(form_data.username)

    if not user or not auth.verify_password(form_data.password, user["hashed_password"]):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token = auth.create_access_token(data={"sub": user["username"]})
    return {"access_token": access_token, "token_type": "bearer"}


# ---------------------------------------------------------------------------
# 3. LOGOUT — blacklists the token in MongoDB so it can't be reused.
# ---------------------------------------------------------------------------
@app.post("/logout", response_model=schemas.MessageResponse)
def logout(
    token: str = Depends(auth.oauth2_scheme),
    current_user: dict = Depends(auth.get_current_user),
):
    mongo_blacklist_token(token)
    return {"message": f"User '{current_user['username']}' logged out successfully"}


# ---------------------------------------------------------------------------
# BONUS: protected route to prove the token/logout logic works end to end
# ---------------------------------------------------------------------------
@app.get("/me", response_model=schemas.UserOut)
def read_current_user(current_user: dict = Depends(auth.get_current_user)):
    return {
        "id": current_user["id"],
        "username": current_user["username"],
        "email": current_user["email"],
    }