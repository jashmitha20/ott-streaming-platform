import os
from datetime import datetime, timedelta, timezone
from typing import Any

import mysql.connector
from dotenv import load_dotenv
from fastapi import Depends, FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from mysql.connector import Error
from passlib.context import CryptContext
from pydantic import BaseModel, EmailStr, Field

load_dotenv()

app = FastAPI(title="OTT Streaming API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "dev_secret")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))


def get_db_connection():
    try:
        return mysql.connector.connect(
            host=os.getenv("MYSQL_HOST", "127.0.0.1"),
            port=int(os.getenv("MYSQL_PORT", "3306")),
            user=os.getenv("MYSQL_USER", "root"),
            password=os.getenv("MYSQL_PASSWORD", ""),
            database=os.getenv("MYSQL_DATABASE", "ott_streaming_db"),
        )
    except Error:
        raise HTTPException(status_code=500, detail="Database connection failed")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)


def create_access_token(data: dict[str, Any], expires_delta: timedelta | None = None):
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET_KEY, algorithm=JWT_ALGORITHM)


def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, JWT_SECRET_KEY, algorithms=[JWT_ALGORITHM])
        user_id: int | None = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")
    return {"user_id": int(user_id)}


class RegisterRequest(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=6, max_length=100)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class WatchHistoryRequest(BaseModel):
    content_id: int
    episode_id: int | None = None
    progress_seconds: int = 0
    completed: bool = False


class SubscriptionRequest(BaseModel):
    plan_id: int
    payment_method: str = Field(default="card")
    amount: float


@app.get("/api/health")
def health_check():
    return {"status": "ok"}


@app.post("/api/auth/register")
def register_user(payload: RegisterRequest):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        email = payload.email.lower().strip()
        name = payload.name.strip()

        cursor.execute("SELECT id FROM `user` WHERE email = %s", (email,))
        if cursor.fetchone():
            raise HTTPException(status_code=400, detail="Email already registered")

        cursor.execute(
            "INSERT INTO `user` (name, email, password) VALUES (%s, %s, %s)",
            (name, email, hash_password(payload.password)),
        )
        conn.commit()
        user_id = cursor.lastrowid
        token = create_access_token({"sub": str(user_id)})
        return {
            "message": "Registration successful",
            "access_token": token,
            "token_type": "bearer",
            "user": {"id": user_id, "name": name, "email": email},
        }
    except HTTPException:
        raise
    except Error:
        conn.rollback()
        raise HTTPException(status_code=500, detail="Registration failed")
    finally:
        cursor.close()
        conn.close()


@app.post("/api/auth/login")
def login_user(payload: LoginRequest):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, email, password FROM `user` WHERE email = %s", (payload.email.lower().strip(),))
        user = cursor.fetchone()
        if not user or not verify_password(payload.password, user["password"]):
            raise HTTPException(status_code=401, detail="Invalid credentials")

        token = create_access_token({"sub": str(user["id"])})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": {"id": user["id"], "name": user["name"], "email": user["email"]},
        }
    except HTTPException:
        raise
    except Error:
        raise HTTPException(status_code=500, detail="Login failed")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/genres")
def get_genres():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name FROM Genre ORDER BY name")
        return cursor.fetchall()
    except Error:
        raise HTTPException(status_code=500, detail="Unable to fetch genres")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/content")
def get_all_content():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT c.id, c.title, c.description, c.release_year, c.content_type, c.thumbnail_url, c.video_url,
                   GROUP_CONCAT(g.name ORDER BY g.name SEPARATOR ', ') AS genres
            FROM Content c
            LEFT JOIN Content_Genre cg ON c.id = cg.content_id
            LEFT JOIN Genre g ON cg.genre_id = g.id
            GROUP BY c.id
            ORDER BY c.created_at DESC
            """
        )
        return cursor.fetchall()
    except Error:
        raise HTTPException(status_code=500, detail="Unable to fetch content")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/content/genre/{genre_name}")
def get_content_by_genre(genre_name: str):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT c.id, c.title, c.description, c.release_year, c.content_type, c.thumbnail_url, c.video_url
            FROM Content c
            INNER JOIN Content_Genre cg ON c.id = cg.content_id
            INNER JOIN Genre g ON cg.genre_id = g.id
            WHERE LOWER(g.name) = LOWER(%s)
            ORDER BY c.created_at DESC
            """,
            (genre_name,),
        )
        return cursor.fetchall()
    except Error:
        raise HTTPException(status_code=500, detail="Unable to fetch genre content")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/content/{content_id}")
def get_content_details(content_id: int):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM Content WHERE id = %s", (content_id,))
        content = cursor.fetchone()
        if not content:
            raise HTTPException(status_code=404, detail="Content not found")

        cursor.execute(
            "SELECT id, season_number, episode_number, title, video_url, duration_minutes FROM Episode WHERE content_id = %s ORDER BY season_number, episode_number",
            (content_id,),
        )
        content["episodes"] = cursor.fetchall()
        return content
    except HTTPException:
        raise
    except Error:
        raise HTTPException(status_code=500, detail="Unable to fetch content details")
    finally:
        cursor.close()
        conn.close()


@app.post("/api/watch-history")
def add_watch_history(payload: WatchHistoryRequest, current_user=Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            INSERT INTO Watch_History (user_id, content_id, episode_id, progress_seconds, completed, last_watched_at)
            VALUES (%s, %s, %s, %s, %s, NOW())
            ON DUPLICATE KEY UPDATE
              episode_id = VALUES(episode_id),
              progress_seconds = VALUES(progress_seconds),
              completed = VALUES(completed),
              last_watched_at = NOW()
            """,
            (
                current_user["user_id"],
                payload.content_id,
                payload.episode_id,
                payload.progress_seconds,
                payload.completed,
            ),
        )
        conn.commit()
        return {"message": "Watch history updated"}
    except Error:
        conn.rollback()
        raise HTTPException(status_code=500, detail="Watch history update failed")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/watch-history")
def get_watch_history(current_user=Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT wh.id, wh.content_id, wh.episode_id, wh.progress_seconds, wh.completed, wh.last_watched_at,
                   c.title, c.thumbnail_url, c.content_type
            FROM Watch_History wh
            INNER JOIN Content c ON c.id = wh.content_id
            WHERE wh.user_id = %s
            ORDER BY wh.last_watched_at DESC
            """,
            (current_user["user_id"],),
        )
        return cursor.fetchall()
    except Error:
        raise HTTPException(status_code=500, detail="Unable to fetch watch history")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/subscriptions/plans")
def get_subscription_plans():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, name, monthly_price, max_screens FROM Subscription_Plan ORDER BY monthly_price")
        return cursor.fetchall()
    except Error:
        raise HTTPException(status_code=500, detail="Unable to fetch subscription plans")
    finally:
        cursor.close()
        conn.close()


@app.post("/api/subscriptions/subscribe")
def subscribe_user(payload: SubscriptionRequest, current_user=Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("SELECT id, monthly_price FROM Subscription_Plan WHERE id = %s", (payload.plan_id,))
        plan = cursor.fetchone()
        if not plan:
            raise HTTPException(status_code=404, detail="Subscription plan not found")
        if float(payload.amount) < float(plan["monthly_price"]):
            raise HTTPException(status_code=400, detail="Amount is less than selected plan price")

        start_date = datetime.now().date()
        end_date = start_date + timedelta(days=30)

        cursor.execute(
            """
            INSERT INTO User_Subscription (user_id, plan_id, start_date, end_date, status)
            VALUES (%s, %s, %s, %s, 'active')
            ON DUPLICATE KEY UPDATE
              plan_id = VALUES(plan_id),
              start_date = VALUES(start_date),
              end_date = VALUES(end_date),
              status = 'active'
            """,
            (current_user["user_id"], payload.plan_id, start_date, end_date),
        )

        cursor.execute(
            """
            INSERT INTO payment (user_id, amount, payment_method, payment_status)
            VALUES (%s, %s, %s, 'success')
            """,
            (current_user["user_id"], payload.amount, payload.payment_method),
        )
        payment_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO user_payments (user_id, payment_id) VALUES (%s, %s)",
            (current_user["user_id"], payment_id),
        )

        cursor.execute(
            """
            INSERT INTO active_subscriptions (user_id, plan_id, valid_until)
            VALUES (%s, %s, %s)
            ON DUPLICATE KEY UPDATE
              plan_id = VALUES(plan_id),
              valid_until = VALUES(valid_until)
            """,
            (current_user["user_id"], payload.plan_id, end_date),
        )

        conn.commit()
        return {"message": "Subscription activated", "plan_id": payload.plan_id, "valid_until": str(end_date)}
    except HTTPException:
        raise
    except Error:
        conn.rollback()
        raise HTTPException(status_code=500, detail="Subscription update failed")
    finally:
        cursor.close()
        conn.close()


@app.get("/api/subscriptions/me")
def get_my_subscription(current_user=Depends(get_current_user)):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            """
            SELECT us.id, us.status, us.start_date, us.end_date, sp.name AS plan_name, sp.monthly_price
            FROM User_Subscription us
            INNER JOIN Subscription_Plan sp ON us.plan_id = sp.id
            WHERE us.user_id = %s
            ORDER BY us.id DESC
            LIMIT 1
            """,
            (current_user["user_id"],),
        )
        subscription = cursor.fetchone()
        return subscription or {}
    except Error:
        raise HTTPException(status_code=500, detail="Unable to fetch subscription")
    finally:
        cursor.close()
        conn.close()