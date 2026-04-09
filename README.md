# AI Employee Manager
### Databases Class Final Project

A Flask + PostgreSQL task management app with employee CRUD, task assignment, and a SQL-based Smart Assign algorithm.

---

## Stack
- **Backend:** Python / Flask
- **Database:** PostgreSQL
- **Frontend:** HTML + CSS (no framework)

---

## Project Structure

```
AI-employee-manager/
├── app.py                  ← Flask backend, all endpoints
├── schema.sql              ← Tables + seed data
├── requirements.txt
├── .env.example            ← Copy this to .env
├── static/
│   └── css/style.css
└── templates/
    ├── base.html
    ├── index.html          ← Dashboard
    ├── employees.html      ← Employee CRUD
    ├── tasks.html          ← Tasks + assign + smart assign
    └── queries.html        ← Demo SQL queries
```

---

## Setup (Mac — Homebrew Postgres)

### 1. Clone the repo
```bash
git clone https://github.com/TannerR20/AI-employee-manager.git
cd AI-employee-manager
```

### 2. Create a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Start PostgreSQL (if not already running)
```bash
brew services start postgresql@16
```
> If you installed a different version replace `postgresql@16` with yours, e.g. `postgresql@15`

### 5. Create the database
```bash
psql postgres
```
Inside psql:
```sql
CREATE DATABASE taskmanager;
\q
```

### 6. Load the schema and seed data
```bash
psql -d taskmanager -f schema.sql
```
You should see `CREATE TABLE` × 5 and several `INSERT` lines. That means it worked.

### 7. Set up your `.env`

```bash
cp .env.example .env
```

**Fix the username** — run `whoami` to get your Mac username (e.g. `axelreich`), then:
```bash
sed -i '' 's/DB_USER=postgres/DB_USER=YOUR_MAC_USERNAME/' .env
```

**Fix the secret key** — without this, add/edit/delete will crash with a RuntimeError:
```bash
sed -i '' 's/SECRET_KEY=/SECRET_KEY=supersecretkey123/' .env
```

Your final `.env` should look exactly like this:
```
DB_HOST=localhost
DB_PORT=5432
DB_NAME=taskmanager
DB_USER=your_mac_username
DB_PASSWORD=
SECRET_KEY=supersecretkey123
```

### 8. Run the app
```bash
python3 app.py
```

Open **http://localhost:5000** in your browser. 🎉

---

## Pages

| URL | What it does |
|-----|-------------|
| `/` | Dashboard — stats + recent tasks |
| `/employees` | Add, edit, delete employees |
| `/tasks` | Create tasks, assign to employees, Smart Assign |
| `/queries` | Three demo SQL queries for the TA |

---

## Endpoints

| Method | URL | Description |
|--------|-----|-------------|
| GET | `/` | Dashboard |
| GET | `/employees` | List all employees |
| POST | `/employees` | Create employee |
| POST | `/employees/<id>` | Update employee |
| POST | `/employees/<id>/delete` | Delete employee |
| GET | `/tasks` | List all tasks (JOIN query) |
| POST | `/tasks` | Create task |
| POST | `/tasks/<id>/assign` | Assign employee to task |
| GET | `/assign/recommend/<task_id>` | Smart assign — ranked employees JSON |
| GET | `/queries` | Demo queries page |

---

## Database Schema

```sql
Team(team_number PK, department)

Employee(employee_id PK, name, occupation,
         productivity, creativity, teamwork, communication,
         team_number FK → Team)

Project(project_id PK, project_name, description,
        deadline, budget, priority)

Task(task_id PK, project_id FK → Project,
     description, difficulty, estimated_time,
     req_productivity, req_creativity, req_teamwork, req_communication)

Assignment(assignment_id PK,
           task_id FK → Task,
           employee_id FK → Employee,   -- NULL if assigned to team
           team_number FK → Team)       -- NULL if assigned to employee
           -- CHECK: exactly one must be non-null
```

---

## Demo Script (for the TA)

Run through these 6 actions during the demo:

| # | Action | SQL operation |
|---|--------|--------------|
| 1 | `/employees` → Add a new employee | `INSERT` |
| 2 | Click Edit on any employee → change a score | `UPDATE` |
| 3 | Delete an employee | `DELETE` |
| 4 | `/queries` → Query 1, click "Show SQL" | `JOIN` (4 tables) |
| 5 | Query 2, click "Show SQL" | `GROUP BY` aggregate |
| 6 | `/tasks` → click 🤖 Smart on any task | Scoring algorithm query |

---

## Smart Assign — How it works

No ML needed. It's a weighted dot-product query in pure SQL:

```sql
SELECT e.employee_id, e.name,
       ROUND((
           e.productivity  * t.req_productivity  +
           e.creativity    * t.req_creativity    +
           e.teamwork      * t.req_teamwork      +
           e.communication * t.req_communication
       )::NUMERIC, 2) AS match_score
FROM Employee e
CROSS JOIN Task t
WHERE t.task_id = :task_id
ORDER BY match_score DESC;
```

The employee with the highest score is the best match for that task's requirements.

---

## Common Errors

| Error | Fix |
|-------|-----|
| `role "postgres" does not exist` | Use your Mac username in `.env` — run `whoami` to find it, then use the `sed` command in step 7 |
| `database "axelreich" does not exist` | Connect with `psql postgres` not `psql -U $(whoami)` |
| `RuntimeError: No secret key set` — crashes on add/edit/delete | Run the `sed` secret key command in step 7 |
| `ModuleNotFoundError: flask` | Make sure venv is active (`source .venv/bin/activate`) then `pip install -r requirements.txt` |
| Port 5000 already in use | Change `port=5000` to `port=5001` at the bottom of `app.py` |
| `psql: command not found` | Run `brew services start postgresql@16` first |
