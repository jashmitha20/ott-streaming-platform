# OTT Streaming Web Application (College DB Project)

This project is split into three independent modules:
- `frontend` → React Netflix-style UI
- `backend` → FastAPI REST API + JWT + bcrypt
- `database` → MySQL schema, sample data, and verification SQL

## 1) Database Setup (MySQL)

### Start MySQL on macOS
Use one of the following methods:

```bash
brew services start mysql
```

or if installed via DMG:

```bash
mysql.server start
```

### Create/verify tables and load sample data

```bash
mysql -u root -p < database/schema.sql
mysql -u root -p < database/seed.sql
```

### Verify database visibility in MySQL CLI

```bash
mysql -u root -p
```

Inside MySQL shell:

```sql
SHOW DATABASES;
USE ott_streaming_db;
SHOW TABLES;
SOURCE /Users/new/ott-streaming-webapp/database/verify.sql;
```

You can also open MySQL Workbench and refresh schemas to see `ott_streaming_db`.

## 2) Backend Setup (FastAPI)

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `backend/.env` with your MySQL password and desired JWT secret.
Keep this terminal open for backend.

Run backend server:

```bash
uvicorn app.main:app --reload --port 8000
```

API base URL: `http://localhost:8000/api`
Swagger docs: `http://localhost:8000/docs`

## 3) Frontend Setup (React + Vite)

Open a new terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend URL: `http://localhost:5173`
If needed, you can point frontend to a different backend URL:

```bash
echo 'VITE_API_BASE_URL=http://localhost:8000/api' > frontend/.env
```

## 4) Required APIs Implemented

- `POST /api/auth/register` → insert into `user`
- `POST /api/auth/login` → password hash verification + JWT
- `GET /api/content` → all content rows
- `GET /api/content/genre/{genre_name}` → filter by genre
- `GET /api/content/{content_id}` → single content + episodes
- `POST /api/watch-history` → insert/update `Watch_History`
- `GET /api/watch-history` → user continue-watching list
- `POST /api/subscriptions/subscribe` → update `User_Subscription`, add payment rows
- `GET /api/subscriptions/me` → active subscription
- `GET /api/subscriptions/plans` → available plans for UI
- `GET /api/genres`

## 5) curl API Testing Examples

Register:

```bash
curl -X POST http://localhost:8000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"name":"Demo User","email":"demo@example.com","password":"demo1234"}'
```

Login:

```bash
curl -X POST http://localhost:8000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"demo@example.com","password":"demo1234"}'
```

Get all content:

```bash
curl http://localhost:8000/api/content
```

Add watch history (replace `YOUR_JWT`):

```bash
curl -X POST http://localhost:8000/api/watch-history \
  -H "Authorization: Bearer YOUR_JWT" \
  -H "Content-Type: application/json" \
  -d '{"content_id":1,"episode_id":null,"progress_seconds":900,"completed":false}'
```

Subscribe user (replace `YOUR_JWT`):

```bash
curl -X POST http://localhost:8000/api/subscriptions/subscribe \
  -H "Authorization: Bearer YOUR_JWT" \
  -H "Content-Type: application/json" \
  -d '{"plan_id":2,"payment_method":"card","amount":399}'
```

## 6) Project Structure

```text
ott-streaming-webapp/
├── frontend/
├── backend/
└── database/
```

## 7) Recommended local run order (3 terminals)

Terminal 1 (MySQL):

```bash
brew services start mysql
mysql -u root -p < /Users/new/ott-streaming-webapp/database/schema.sql
mysql -u root -p < /Users/new/ott-streaming-webapp/database/seed.sql
```

Terminal 2 (Backend):

```bash
cd /Users/new/ott-streaming-webapp/backend
source .venv/bin/activate
uvicorn app.main:app --reload --port 8000
```

Terminal 3 (Frontend):

```bash
cd /Users/new/ott-streaming-webapp/frontend
npm run dev
```

Then open `http://localhost:5173`, register a new user, and login.
