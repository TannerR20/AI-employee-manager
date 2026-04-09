"""
Task Manager — Flask Backend
Run: python app.py
Requires: pip install flask psycopg2-binary python-dotenv
"""

import os
from flask import Flask, request, jsonify, render_template, redirect, url_for, flash
import psycopg2
import psycopg2.extras
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY", "dev-secret-key-change-me")

# ─── DB connection ────────────────────────────────────────────────────────────

def get_db():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", 5432),
        dbname=os.getenv("DB_NAME", "taskmanager"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
        cursor_factory=psycopg2.extras.RealDictCursor
    )

def query(sql, params=(), one=False, commit=False):
    conn = get_db()
    cur  = conn.cursor()
    cur.execute(sql, params)
    if commit:
        conn.commit()
        conn.close()
        return None
    result = cur.fetchone() if one else cur.fetchall()
    conn.close()
    return result

# ─── EMPLOYEES ────────────────────────────────────────────────────────────────

@app.route("/employees", methods=["GET"])
def list_employees():
    employees = query("""
        SELECT e.*, t.department
        FROM Employee e
        LEFT JOIN Team t ON e.team_number = t.team_number
        ORDER BY e.employee_id
    """)
    teams = query("SELECT * FROM Team ORDER BY team_number")
    if request.headers.get("Accept") == "application/json":
        return jsonify([dict(r) for r in employees])
    return render_template("employees.html", employees=employees, teams=teams)


@app.route("/employees", methods=["POST"])
def create_employee():
    d = request.form
    query("""
        INSERT INTO Employee (name, occupation, productivity, creativity, teamwork, communication, team_number)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        d["name"], d.get("occupation"),
        float(d.get("productivity", 5)), float(d.get("creativity", 5)),
        float(d.get("teamwork", 5)),     float(d.get("communication", 5)),
        d.get("team_number") or None
    ), commit=True)
    flash("Employee created!", "success")
    return redirect(url_for("list_employees"))


@app.route("/employees/<int:eid>", methods=["POST"])
def update_employee(eid):
    """HTML forms can't do PUT, so we use POST with _method=PUT override."""
    if request.form.get("_method") == "DELETE":
        return delete_employee(eid)

    d = request.form
    query("""
        UPDATE Employee
        SET name=%s, occupation=%s, productivity=%s, creativity=%s,
            teamwork=%s, communication=%s, team_number=%s
        WHERE employee_id=%s
    """, (
        d["name"], d.get("occupation"),
        float(d.get("productivity", 5)), float(d.get("creativity", 5)),
        float(d.get("teamwork", 5)),     float(d.get("communication", 5)),
        d.get("team_number") or None,
        eid
    ), commit=True)
    flash("Employee updated!", "success")
    return redirect(url_for("list_employees"))


@app.route("/employees/<int:eid>/delete", methods=["POST"])
def delete_employee(eid):
    query("DELETE FROM Employee WHERE employee_id=%s", (eid,), commit=True)
    flash("Employee deleted.", "info")
    return redirect(url_for("list_employees"))

# ─── TASKS ────────────────────────────────────────────────────────────────────

@app.route("/tasks", methods=["GET"])
def list_tasks():
    tasks = query("""
        SELECT t.*,
               p.project_name,
               e.name  AS assigned_employee,
               tm.department AS assigned_team,
               a.assignment_id
        FROM Task t
        JOIN Project p ON t.project_id = p.project_id
        LEFT JOIN Assignment a  ON t.task_id = a.task_id
        LEFT JOIN Employee e    ON a.employee_id = e.employee_id
        LEFT JOIN Team tm       ON a.team_number = tm.team_number
        ORDER BY t.task_id
    """)
    projects  = query("SELECT * FROM Project ORDER BY project_id")
    employees = query("SELECT * FROM Employee ORDER BY name")
    if request.headers.get("Accept") == "application/json":
        return jsonify([dict(r) for r in tasks])
    return render_template("tasks.html", tasks=tasks, projects=projects, employees=employees)


@app.route("/tasks", methods=["POST"])
def create_task():
    d = request.form
    query("""
        INSERT INTO Task (project_id, description, difficulty, estimated_time,
                          req_productivity, req_creativity, req_teamwork, req_communication)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        int(d["project_id"]),
        d["description"],
        int(d.get("difficulty", 3)),
        float(d.get("estimated_time", 0)),
        float(d.get("req_productivity", 0)),
        float(d.get("req_creativity", 0)),
        float(d.get("req_teamwork", 0)),
        float(d.get("req_communication", 0)),
    ), commit=True)
    flash("Task created!", "success")
    return redirect(url_for("list_tasks"))


@app.route("/tasks/<int:tid>/assign", methods=["POST"])
def assign_task(tid):
    employee_id = request.form.get("employee_id") or None
    # Remove any existing assignment first
    query("DELETE FROM Assignment WHERE task_id=%s", (tid,), commit=True)
    if employee_id:
        query(
            "INSERT INTO Assignment (task_id, employee_id) VALUES (%s, %s)",
            (tid, int(employee_id)), commit=True
        )
        flash("Task assigned!", "success")
    else:
        flash("Assignment removed.", "info")
    return redirect(url_for("list_tasks"))

# ─── QUERIES (DEMO PAGE) ──────────────────────────────────────────────────────

@app.route("/queries")
def demo_queries():
    # Query 1: JOIN — all tasks with assigned employee/team
    join_query = """
        SELECT t.task_id, t.description, t.difficulty,
               p.project_name,
               COALESCE(e.name, '—')       AS assigned_employee,
               COALESCE(tm.department, '—') AS assigned_team
        FROM Task t
        JOIN Project p ON t.project_id = p.project_id
        LEFT JOIN Assignment a ON t.task_id = a.task_id
        LEFT JOIN Employee e   ON a.employee_id = e.employee_id
        LEFT JOIN Team tm      ON a.team_number = tm.team_number
        ORDER BY t.task_id
    """
    join_results = query(join_query)

    # Query 2: AGGREGATE — avg scores per department
    agg_query = """
        SELECT tm.department,
               ROUND(AVG(e.productivity)::NUMERIC,  2) AS avg_productivity,
               ROUND(AVG(e.creativity)::NUMERIC,    2) AS avg_creativity,
               ROUND(AVG(e.teamwork)::NUMERIC,      2) AS avg_teamwork,
               ROUND(AVG(e.communication)::NUMERIC, 2) AS avg_communication,
               COUNT(e.employee_id) AS headcount
        FROM Team tm
        JOIN Employee e ON e.team_number = tm.team_number
        GROUP BY tm.department
        ORDER BY avg_productivity DESC
    """
    agg_results = query(agg_query)

    # Query 3: Tasks ranked by difficulty with project info
    rank_query = """
        SELECT t.task_id, t.description, t.difficulty, t.estimated_time,
               p.project_name, p.priority,
               COALESCE(e.name, 'Unassigned') AS assigned_to
        FROM Task t
        JOIN Project p ON t.project_id = p.project_id
        LEFT JOIN Assignment a ON t.task_id = a.task_id
        LEFT JOIN Employee e   ON a.employee_id = e.employee_id
        ORDER BY t.difficulty DESC, p.priority DESC
    """
    rank_results = query(rank_query)

    return render_template("queries.html",
        join_results=join_results,
        agg_results=agg_results,
        rank_results=rank_results,
        join_sql=join_query.strip(),
        agg_sql=agg_query.strip(),
        rank_sql=rank_query.strip(),
    )

# ─── SMART ASSIGN (AI feature) ───────────────────────────────────────────────

@app.route("/assign/recommend/<int:task_id>")
def recommend(task_id):
    results = query("""
        SELECT e.employee_id, e.name, e.occupation,
               e.productivity, e.creativity, e.teamwork, e.communication,
               ROUND((
                   e.productivity  * t.req_productivity  +
                   e.creativity    * t.req_creativity    +
                   e.teamwork      * t.req_teamwork      +
                   e.communication * t.req_communication
               )::NUMERIC, 2) AS match_score
        FROM Employee e
        CROSS JOIN Task t
        WHERE t.task_id = %s
        ORDER BY match_score DESC
    """, (task_id,))
    task = query("SELECT * FROM Task WHERE task_id=%s", (task_id,), one=True)
    return jsonify({
        "task_id": task_id,
        "task_description": task["description"] if task else "",
        "ranked_employees": [dict(r) for r in results]
    })

# ─── DASHBOARD ────────────────────────────────────────────────────────────────

@app.route("/")
def dashboard():
    stats = {
        "employees": query("SELECT COUNT(*) AS n FROM Employee", one=True)["n"],
        "tasks":     query("SELECT COUNT(*) AS n FROM Task",     one=True)["n"],
        "projects":  query("SELECT COUNT(*) AS n FROM Project",  one=True)["n"],
        "assigned":  query("SELECT COUNT(*) AS n FROM Assignment", one=True)["n"],
    }
    recent_tasks = query("""
        SELECT t.description, p.project_name, t.difficulty,
               COALESCE(e.name, 'Unassigned') AS assigned_to
        FROM Task t
        JOIN Project p ON t.project_id = p.project_id
        LEFT JOIN Assignment a ON t.task_id = a.task_id
        LEFT JOIN Employee e   ON a.employee_id = e.employee_id
        ORDER BY t.task_id DESC LIMIT 5
    """)
    return render_template("index.html", stats=stats, recent_tasks=recent_tasks)

# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app.run(debug=True, port=5000)
