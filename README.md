# Vistula Task Manager — Semester Project (Team Project – IT)

A full-stack web-based task management application built with **Python (FastAPI)**, **SQLite**, and a responsive **HTML/CSS/JavaScript** frontend for the **Team Project – IT** course at Vistula University.

## Authors & Team Contributions

| Team Member | Student ID | GitHub Account | Primary Contributions |
| :--- | :--- | :--- | :--- |
| Member 1 | **73479** | `vistula-team-project-73479` | Repository setup, SQLite persistence layer (`backend/database.py`), core FastAPI CRUD REST API (`backend/main.py`), initial responsive web UI (`frontend/`), screenshots, final `README.md` documentation, code reviews & PR merges |
| Member 2 | **72365** | `vistula-team-project-72365` | Backend search & priority/status filtering (`GET /api/tasks`), task statistics endpoint (`GET /api/stats`), frontend filter bar & live completed counter, automated API verification script (`scripts/test_api.py`), testing & PR review |

---

## Core Features

- **Full CRUD Persistence:** Create, read, update (edit details or toggle completion), and delete tasks stored permanently in a local SQLite database (`tasks.db`).
- **Search & Filtering:** Filter tasks dynamically via REST query parameters (`?q=`, `?priority=`, `?completed=`) from the web UI or directly through the API.
- **Live Task Statistics:** Real-time total, completed, and pending task counts served by `GET /api/stats`.
- **Single-Command Local Setup:** FastAPI serves the REST API (`/api/*`), interactive OpenAPI/Swagger documentation (`/docs`), and static frontend (`/`) from one server process.
- **Automated Verification:** Includes a zero-dependency Python verification script (`scripts/test_api.py`) that tests the full CRUD, filtering, and statistics lifecycle against the running API.

---

## System Architecture

The application uses a layered client-server architecture where the browser frontend communicates exclusively with the FastAPI backend over JSON/HTTP, and the backend manages persistent relational storage in SQLite.

```mermaid
flowchart LR
    Browser["Web Browser<br/>HTML5 / CSS3 / Vanilla JS"] -->|HTTP / JSON| API["FastAPI REST Backend<br/>backend/main.py"]
    API -->|Parameterized SQL| DBLayer["Database Layer<br/>backend/database.py"]
    DBLayer -->|Read / Write| SQLite[("SQLite Database<br/>tasks.db")]
```

### Technology Stack

- **Backend:** Python 3, FastAPI, Uvicorn, Pydantic
- **Database:** SQLite3 (built-in Python standard library)
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Fetch API)
- **Version Control & Collaboration:** Git & GitHub (feature branches, Pull Requests, code reviews)

### Database Schema (`tasks` table)

| Column | Type | Constraints | Description |
| :--- | :--- | :--- | :--- |
| `id` | `INTEGER` | `PRIMARY KEY AUTOINCREMENT` | Unique task identifier |
| `title` | `TEXT` | `NOT NULL` | Task title (1–150 characters) |
| `description` | `TEXT` | `NOT NULL DEFAULT ''` | Optional task notes (up to 500 characters) |
| `priority` | `TEXT` | `NOT NULL DEFAULT 'medium'` | `low`, `medium`, or `high` |
| `completed` | `INTEGER` | `NOT NULL DEFAULT 0` | Completion flag (`0` = active, `1` = completed) |
| `created_at` | `TEXT` | `NOT NULL` | UTC ISO-8601 creation timestamp |

### Repository Structure

```text
semester-project-task-manager-73479-72365/
├── backend/
│   ├── __init__.py
│   ├── database.py          # SQLite connection manager & schema initialization
│   └── main.py              # FastAPI REST API endpoints & static frontend serving
├── frontend/
│   ├── index.html           # Main task manager interface
│   ├── style.css            # Responsive styling & priority badges
│   └── app.js               # Fetch API CRUD logic, search & filter controls
├── scripts/
│   └── test_api.py          # Automated end-to-end API smoke test
├── doc/
│   └── screenshots/         # Application, Swagger UI & GitHub PR evidence
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Setup & Run Instructions (Reproducible Local Demonstration)

### Prerequisites

- Python 3.10+ installed (`python3 --version`)
- Git

### 1. Clone the Repository

```bash
git clone [https://github.com/vistula-team-project-73479/semester-project-task-manager-73479-72365.git](https://github.com/vistula-team-project-73479/semester-project-task-manager-73479-72365.git)
cd semester-project-task-manager-73479-72365
```

### 2. Create a Virtual Environment & Install Dependencies

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 3. Run the Application

```bash
uvicorn backend.main:app --reload
```

- **Web Application:** `http://127.0.0.1:8000`
- **Interactive API Docs (Swagger UI):** `http://127.0.0.1:8000/docs`

*(The SQLite database file `tasks.db` is created automatically on first startup.)*

### 4. Run Automated API Verification

With the server running in Terminal 1, open a second terminal in the project root and run:

```bash
python3 scripts/test_api.py
```

Expected output:
```text
PASS: GET /api/health
PASS: POST /api/tasks (id=...)
PASS: GET /api/tasks?priority=high&q=Smoke
PASS: PUT /api/tasks/...
PASS: GET /api/stats -> {'total': ..., 'completed': ..., 'pending': ...}
PASS: DELETE /api/tasks/...

All API verification checks passed.
```

---

## REST API Reference & Examples

| Method | Endpoint | Description |
| :--- | :--- | :--- |
| `GET` | `/api/health` | Health check |
| `GET` | `/api/stats` | Returns total, completed, and pending task counts |
| `GET` | `/api/tasks` | List tasks (optional query params: `q`, `priority`, `completed`) |
| `GET` | `/api/tasks/{id}` | Retrieve a single task by ID |
| `POST` | `/api/tasks` | Create a new task |
| `PUT` | `/api/tasks/{id}` | Update task fields or completion status |
| `DELETE` | `/api/tasks/{id}` | Delete a task by ID |

### Example `curl` Requests

**Create a task:**
```bash
curl -X POST [http://127.0.0.1:8000/api/tasks](http://127.0.0.1:8000/api/tasks) \
  -H "Content-Type: application/json" \
  -d '{"title":"Submit semester project","description":"Upload repo URL to Platon","priority":"high"}'
```

**List and filter tasks:**
```bash
curl "[http://127.0.0.1:8000/api/tasks?priority=high&completed=false&q=semester](http://127.0.0.1:8000/api/tasks?priority=high&completed=false&q=semester)"
```

**Mark a task as completed:**
```bash
curl -X PUT [http://127.0.0.1:8000/api/tasks/1](http://127.0.0.1:8000/api/tasks/1) \
  -H "Content-Type: application/json" \
  -d '{"completed":true}'
```

**Get task statistics:**
```bash
curl [http://127.0.0.1:8000/api/stats](http://127.0.0.1:8000/api/stats)
```

**Delete a task:**
```bash
curl -X DELETE [http://127.0.0.1:8000/api/tasks/1](http://127.0.0.1:8000/api/tasks/1)
```

---

## Git Collaboration Workflow

All features and documentation were developed on dedicated feature branches and merged into `main` via Pull Requests:

1. `feature/backend-api-73479` — SQLite database layer and FastAPI CRUD API (`73479`)
2. `feature/frontend-ui-73479` — Web frontend UI and static integration (`73479`)
3. `feature/search-filter-72365` — Search, priority/status filters, `/api/stats`, and `scripts/test_api.py` (`72365`)
4. `docs/readme-screenshots-73479` — Application screenshots and final project documentation (`73479`)

---

## Application Screenshots

### 1. Task Manager Web Interface
![Application Overview](doc/screenshots/01-app-overview.png)

### 2. Search & Priority/Status Filtering
![Search and Filtering](doc/screenshots/02-search-filter.png)

### 3. FastAPI Interactive Documentation (`/docs`)
![Swagger API Docs](doc/screenshots/03-swagger-docs.png)

### 4. GitHub Pull Requests & Team Collaboration
![Merged Pull Requests](doc/screenshots/04-pull-requests.png)
