# WarmthLoop – Campus Winter Essentials Exchange

WarmthLoop is a campus platform for sharing, borrowing, and exchanging winter essentials (jackets, blankets, heaters, sweaters, etc.).

This repository currently contains **Task 1: Project Foundation** — a clean, runnable React + Vite frontend wired to a modular Python + FastAPI backend with a `GET /health` endpoint. No AWS resources are deployed yet.

## Tech Stack

- **Frontend:** React + Vite (JavaScript)
- **Backend:** Python + FastAPI + Pydantic
- **Database (planned):** AWS DynamoDB
- **Cloud Backend (planned):** AWS Lambda + API Gateway (via Mangum + AWS SAM)
- **Frontend Hosting (planned):** AWS Amplify

## Project Structure

```text
warmthloop-winter-hacks/
├── .gitignore
├── LICENSE
├── README.md
├── backend/
│   ├── .env.example
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── app/
│   │   ├── main.py                  # FastAPI app, CORS, route registration
│   │   ├── core/
│   │   │   └── config.py            # Environment-backed settings
│   │   ├── routes/
│   │   │   └── health.py            # GET /health endpoint
│   │   ├── services/
│   │   │   └── health_service.py    # Business logic for health check
│   │   ├── db/
│   │   │   └── dynamodb.py          # Placeholder for future DynamoDB access
│   │   └── models/
│   │       └── health.py            # Pydantic response model
│   └── tests/
│       └── test_health.py           # Pytest check for GET /health
└── frontend/
    ├── .env.example
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        └── services/
            └── api.js               # Centralized API client
```

## Prerequisites

- **Python** 3.11+ (tested with Python 3.13)
- **Node.js** 18+ and **npm** (tested with Node 22)

## Local Setup & Execution

### 1. Backend (FastAPI)

Open a terminal in the project root:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

> On macOS/Linux, activate with `source .venv/bin/activate` and copy with `cp .env.example .env`.

Start the FastAPI development server:

```powershell
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Once running:
- Health endpoint: `http://127.0.0.1:8000/health`
- Interactive Swagger docs: `http://127.0.0.1:8000/docs`

### 2. Frontend (React + Vite)

Open a **second** terminal in the project root:

```powershell
cd frontend
npm install
Copy-Item .env.example .env
npm run dev
```

> **Windows PowerShell tip:** If PowerShell blocks `npm` due to execution policy (`running scripts is disabled`), use `npm.cmd` instead (e.g., `npm.cmd install` and `npm.cmd run dev`).

Open the URL printed by Vite (default: `http://localhost:5173`). It calls `GET /health` on the backend and displays the live connection status.

## Running Backend Tests

From inside `backend/` with the virtual environment activated:

```powershell
pytest
```

## Environment Variables

Never commit real `.env` files or AWS credentials to Git. Only commit `.env.example` templates.

### `backend/.env`

| Variable | Default | Purpose |
| --- | --- | --- |
| `APP_NAME` | `WarmthLoop API` | Service display name |
| `APP_ENV` | `development` | Current runtime environment |
| `APP_VERSION` | `0.1.0` | API version string |
| `CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Allowed frontend origins |
| `AWS_REGION` | `ap-south-1` | Future AWS region (unused in Task 1) |
| `DYNAMODB_TABLE_NAME` | `warmthloop-items-dev` | Future DynamoDB table (unused in Task 1) |

### `frontend/.env`

| Variable | Default | Purpose |
| --- | --- | --- |
| `VITE_API_BASE_URL` | `http://127.0.0.1:8000` | Base URL for backend API requests |
