-- ============================================================
-- Task Manager DB  |  Databases Class Final Project
-- ============================================================

DROP TABLE IF EXISTS Assignment CASCADE;
DROP TABLE IF EXISTS Task CASCADE;
DROP TABLE IF EXISTS Project CASCADE;
DROP TABLE IF EXISTS Employee CASCADE;
DROP TABLE IF EXISTS Team CASCADE;

-- Core tables
CREATE TABLE Team (
    team_number  SERIAL PRIMARY KEY,
    department   VARCHAR(100) NOT NULL
);

CREATE TABLE Employee (
    employee_id    SERIAL PRIMARY KEY,
    name           VARCHAR(100) NOT NULL,
    occupation     VARCHAR(100),
    productivity   FLOAT CHECK (productivity  BETWEEN 0 AND 10) DEFAULT 5,
    creativity     FLOAT CHECK (creativity    BETWEEN 0 AND 10) DEFAULT 5,
    teamwork       FLOAT CHECK (teamwork      BETWEEN 0 AND 10) DEFAULT 5,
    communication  FLOAT CHECK (communication BETWEEN 0 AND 10) DEFAULT 5,
    team_number    INT REFERENCES Team(team_number) ON DELETE SET NULL
);

CREATE TABLE Project (
    project_id    SERIAL PRIMARY KEY,
    project_name  VARCHAR(150) NOT NULL,
    description   TEXT,
    deadline      DATE,
    budget        NUMERIC(12,2),
    priority      VARCHAR(20) CHECK (priority IN ('Low','Medium','High')) DEFAULT 'Medium'
);

CREATE TABLE Task (
    task_id            SERIAL PRIMARY KEY,
    project_id         INT REFERENCES Project(project_id) ON DELETE CASCADE,
    description        VARCHAR(200) NOT NULL,
    difficulty         INT CHECK (difficulty BETWEEN 1 AND 5) DEFAULT 3,
    estimated_time     FLOAT,                     -- hours
    req_productivity   FLOAT DEFAULT 0,
    req_creativity     FLOAT DEFAULT 0,
    req_teamwork       FLOAT DEFAULT 0,
    req_communication  FLOAT DEFAULT 0
);

CREATE TABLE Assignment (
    assignment_id  SERIAL PRIMARY KEY,
    task_id        INT NOT NULL REFERENCES Task(task_id) ON DELETE CASCADE,
    employee_id    INT REFERENCES Employee(employee_id) ON DELETE SET NULL,
    team_number    INT REFERENCES Team(team_number) ON DELETE SET NULL,
    assigned_at    TIMESTAMP DEFAULT NOW(),
    CONSTRAINT one_assignee CHECK (
        (employee_id IS NOT NULL AND team_number IS NULL) OR
        (employee_id IS NULL AND team_number IS NOT NULL)
    )
);

-- ============================================================
-- SEED DATA
-- ============================================================

INSERT INTO Team (department) VALUES
    ('Engineering'),
    ('Design'),
    ('Marketing'),
    ('Data Science');

INSERT INTO Employee (name, occupation, productivity, creativity, teamwork, communication, team_number) VALUES
    ('Alice Chen',    'Software Engineer', 9.0, 7.5, 8.0, 8.5, 1),
    ('Bob Martinez',  'UX Designer',       6.0, 9.5, 7.0, 8.0, 2),
    ('Carol Smith',   'Data Analyst',      8.5, 6.0, 7.5, 7.0, 4),
    ('David Lee',     'Backend Dev',       9.5, 6.5, 6.0, 7.5, 1),
    ('Eva Brown',     'Marketing Lead',    7.0, 8.5, 9.0, 9.5, 3),
    ('Frank Wilson',  'ML Engineer',       8.0, 7.0, 7.0, 6.5, 4),
    ('Grace Kim',     'Frontend Dev',      7.5, 9.0, 8.5, 8.0, 1),
    ('Henry Park',    'Product Manager',   7.0, 8.0, 9.5, 9.0, NULL);

INSERT INTO Project (project_name, description, deadline, budget, priority) VALUES
    ('Website Redesign',   'Full overhaul of company website',          '2025-06-01', 50000,  'High'),
    ('Data Pipeline',      'ETL pipeline for analytics warehouse',      '2025-07-15', 30000,  'Medium'),
    ('Mobile App v2',      'Second version of the customer mobile app', '2025-09-01', 80000,  'High'),
    ('Marketing Campaign', 'Q3 digital marketing push',                 '2025-05-30', 20000,  'Low');

INSERT INTO Task (project_id, description, difficulty, estimated_time, req_productivity, req_creativity, req_teamwork, req_communication) VALUES
    (1, 'Redesign homepage layout',         3, 16,  5.0, 9.0, 6.0, 7.0),
    (1, 'Implement responsive CSS',         2, 8,   7.0, 7.0, 5.0, 5.0),
    (2, 'Build ingestion service',          4, 24,  9.0, 5.0, 6.0, 6.0),
    (2, 'Write transformation scripts',     3, 12,  8.5, 5.5, 5.0, 5.0),
    (3, 'Set up push notifications',        3, 10,  8.0, 6.0, 7.0, 7.5),
    (3, 'Design onboarding flow',           2, 8,   5.0, 9.5, 8.0, 8.5),
    (4, 'Create social media assets',       2, 6,   5.0, 9.0, 7.0, 9.0),
    (4, 'Write campaign copy',              2, 5,   6.0, 8.5, 6.5, 9.5);

INSERT INTO Assignment (task_id, employee_id, team_number) VALUES
    (1, 2,    NULL),   -- Bob on homepage redesign
    (3, 4,    NULL),   -- David on ingestion service
    (7, NULL, 3);      -- Marketing team on social assets

-- ============================================================
-- DEMO QUERIES  (run these during the TA demo)
-- ============================================================

-- Query 1: JOIN — Tasks with their assigned employee or team
-- SELECT t.task_id, t.description, t.difficulty,
--        p.project_name,
--        e.name AS assigned_employee,
--        tm.department AS assigned_team
-- FROM Task t
-- JOIN Project p ON t.project_id = p.project_id
-- LEFT JOIN Assignment a ON t.task_id = a.task_id
-- LEFT JOIN Employee e  ON a.employee_id = e.employee_id
-- LEFT JOIN Team tm     ON a.team_number = tm.team_number
-- ORDER BY t.task_id;

-- Query 2: AGGREGATE — Average attribute scores per department
-- SELECT tm.department,
--        ROUND(AVG(e.productivity)::NUMERIC, 2)  AS avg_productivity,
--        ROUND(AVG(e.creativity)::NUMERIC, 2)    AS avg_creativity,
--        ROUND(AVG(e.teamwork)::NUMERIC, 2)      AS avg_teamwork,
--        ROUND(AVG(e.communication)::NUMERIC, 2) AS avg_communication,
--        COUNT(e.employee_id) AS headcount
-- FROM Team tm
-- JOIN Employee e ON e.team_number = tm.team_number
-- GROUP BY tm.department
-- ORDER BY avg_productivity DESC;

-- Query 3: SMART ASSIGN — Best employee match for a task (scoring algorithm)
-- SELECT e.employee_id, e.name, e.occupation,
--        ROUND((
--            e.productivity  * t.req_productivity  +
--            e.creativity    * t.req_creativity    +
--            e.teamwork      * t.req_teamwork      +
--            e.communication * t.req_communication
--        )::NUMERIC, 2) AS match_score
-- FROM Employee e
-- CROSS JOIN Task t
-- WHERE t.task_id = :task_id
--   AND e.employee_id NOT IN (
--       SELECT employee_id FROM Assignment WHERE employee_id IS NOT NULL
--   )
-- ORDER BY match_score DESC
-- LIMIT 5;
