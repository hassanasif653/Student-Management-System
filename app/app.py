from flask import Flask, request, redirect, url_for, render_template_string
import sqlite3
import os

app = Flask(__name__)

DB_PATH = os.path.join(os.path.dirname(__file__), "students.db")


# Connect to database
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


# Create students table
def init_db():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            course TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# HTML page
HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Student Management System</title>
    <style>
        :root {
            --bg: #f4f7fb;
            --surface: #ffffff;
            --surface-subtle: #f8fafc;
            --text: #0f172a;
            --muted: #64748b;
            --border: #e2e8f0;
            --primary: #0f766e;
            --primary-hover: #115e59;
            --primary-soft: #ccfbf1;
            --amber-bg: #fef3c7;
            --amber-text: #92400e;
            --danger: #dc2626;
            --danger-bg: #fef2f2;
            --danger-border: #fecaca;
            --radius: 14px;
            --shadow: 0 10px 30px -10px rgba(15, 23, 42, 0.08), 0 1px 3px rgba(15, 23, 42, 0.04);
        }

        * {
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Inter, Arial, sans-serif;
            background: radial-gradient(circle at top left, #e6f4f1 0%, var(--bg) 45%, #eef2ff 100%);
            color: var(--text);
            margin: 0;
            padding: 36px 18px;
            line-height: 1.5;
        }

        .container {
            max-width: 960px;
            margin: auto;
            background: var(--surface);
            padding: 32px;
            border-radius: var(--radius);
            box-shadow: var(--shadow);
            border: 1px solid rgba(226, 232, 240, 0.8);
        }

        .header {
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 12px;
            padding-bottom: 22px;
            border-bottom: 1px solid var(--border);
            margin-bottom: 26px;
        }

        .header h1 {
            margin: 0;
            font-size: 1.65rem;
            font-weight: 700;
            letter-spacing: -0.02em;
        }

        .header p {
            margin: 4px 0 0;
            color: var(--muted);
            font-size: 0.94rem;
        }

        .stat-pill {
            background: var(--primary-soft);
            color: var(--primary);
            font-weight: 600;
            font-size: 0.85rem;
            padding: 7px 14px;
            border-radius: 999px;
        }

        .card {
            background: var(--surface-subtle);
            border: 1px solid var(--border);
            border-radius: 12px;
            padding: 20px;
            margin-bottom: 28px;
        }

        .card-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 10px;
            margin-bottom: 14px;
        }

        .card-header h2 {
            margin: 0;
            font-size: 1.08rem;
            font-weight: 600;
        }

        .editing-badge {
            background: var(--amber-bg);
            color: var(--amber-text);
            font-size: 0.78rem;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 999px;
        }

        .form-grid {
            display: grid;
            grid-template-columns: repeat(3, 1fr) auto;
            gap: 12px;
            align-items: center;
        }

        input {
            width: 100%;
            padding: 11px 14px;
            border: 1px solid #cbd5e1;
            border-radius: 9px;
            font-size: 0.94rem;
            background: #ffffff;
            color: var(--text);
            transition: border-color 0.18s ease, box-shadow 0.18s ease;
        }

        input::placeholder {
            color: #94a3b8;
        }

        input:focus {
            outline: none;
            border-color: var(--primary);
            box-shadow: 0 0 0 3px rgba(15, 118, 110, 0.14);
        }

        .btn {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 11px 18px;
            border-radius: 9px;
            font-size: 0.92rem;
            font-weight: 600;
            border: none;
            cursor: pointer;
            text-decoration: none;
            white-space: nowrap;
            transition: transform 0.1s ease, background-color 0.18s ease, box-shadow 0.18s ease;
        }

        .btn:active {
            transform: scale(0.98);
        }

        .btn-primary {
            background: var(--primary);
            color: #ffffff;
            box-shadow: 0 2px 6px rgba(15, 118, 110, 0.25);
        }

        .btn-primary:hover {
            background: var(--primary-hover);
        }

        .btn-cancel {
            background: #ffffff;
            color: var(--muted);
            border: 1px solid #cbd5e1;
            padding: 7px 12px;
            font-size: 0.82rem;
        }

        .btn-cancel:hover {
            color: var(--text);
            background: #f1f5f9;
        }

        .section-title {
            margin: 0 0 14px;
            font-size: 1.1rem;
            font-weight: 600;
        }

        .table-wrap {
            overflow-x: auto;
            border: 1px solid var(--border);
            border-radius: 12px;
            background: #ffffff;
        }

        table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.93rem;
        }

        th {
            background: var(--surface-subtle);
            color: var(--muted);
            font-size: 0.78rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            padding: 13px 16px;
            text-align: left;
            border-bottom: 1px solid var(--border);
        }

        td {
            padding: 14px 16px;
            border-bottom: 1px solid #f1f5f9;
            vertical-align: middle;
        }

        tbody tr:last-child td {
            border-bottom: none;
        }

        tbody tr:hover {
            background: #f8fafc;
        }

        .id-pill {
            font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
            font-size: 0.82rem;
            color: var(--muted);
            background: #f1f5f9;
            padding: 3px 8px;
            border-radius: 6px;
        }

        .course-badge {
            display: inline-block;
            background: #eff6ff;
            color: #1d4ed8;
            font-size: 0.82rem;
            font-weight: 600;
            padding: 4px 10px;
            border-radius: 999px;
        }

        .actions {
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .btn-edit {
            background: #f1f5f9;
            color: var(--text);
            padding: 6px 12px;
            font-size: 0.83rem;
            border-radius: 7px;
        }

        .btn-edit:hover {
            background: #e2e8f0;
        }

        .btn-delete {
            background: var(--danger-bg);
            color: var(--danger);
            border: 1px solid var(--danger-border);
            padding: 6px 12px;
            font-size: 0.83rem;
            border-radius: 7px;
        }

        .btn-delete:hover {
            background: #fee2e2;
        }

        .empty-state {
            text-align: center;
            padding: 40px 20px;
            color: var(--muted);
        }

        .empty-state p {
            margin: 0;
            font-size: 0.95rem;
        }

        @media (max-width: 760px) {
            .container {
                padding: 20px;
            }
            .form-grid {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
<div class="container">

    <div class="header">
        <div>
            <h1>Student Management System</h1>
            <p>Fast &amp; clean portal to manage student records.</p>
        </div>
        <div class="stat-pill">
            {{ students|length }} {{ 'Student' if students|length == 1 else 'Students' }}
        </div>
    </div>

    <div class="card">
        <div class="card-header">
            <h2>{{ 'Update Student' if student else 'Add New Student' }}</h2>
            {% if student %}
                <div style="display:flex; align-items:center; gap:8px;">
                    <span class="editing-badge">Editing #{{ student.id }}</span>
                    <a href="{{ url_for('home') }}" class="btn btn-cancel">Cancel</a>
                </div>
            {% endif %}
        </div>

        <form method="POST" action="{{ url_for('update_student', student_id=student.id) if student else url_for('add_student') }}">
            <div class="form-grid">
                <input name="name" placeholder="Student Name"
                       value="{{ student.name if student else '' }}" required>

                <input name="email" type="email" placeholder="Email Address"
                       value="{{ student.email if student else '' }}" required>

                <input name="course" placeholder="Course (e.g. CS101)"
                       value="{{ student.course if student else '' }}" required>

                <button type="submit" class="btn btn-primary">
                    {{ 'Update Student' if student else 'Add Student' }}
                </button>
            </div>
        </form>
    </div>

    <h2 class="section-title">All Students</h2>

    <div class="table-wrap">
        {% if students %}
        <table>
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Name</th>
                    <th>Email</th>
                    <th>Course</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                {% for s in students %}
                <tr>
                    <td><span class="id-pill">#{{ s.id }}</span></td>
                    <td><strong>{{ s.name }}</strong></td>
                    <td>{{ s.email }}</td>
                    <td><span class="course-badge">{{ s.course }}</span></td>
                    <td>
                        <div class="actions">
                            <a href="{{ url_for('edit_student', student_id=s.id) }}" class="btn btn-edit">Edit</a>

                            <form method="POST"
                                  action="{{ url_for('delete_student', student_id=s.id) }}"
                                  style="display:inline;">
                                <button class="btn btn-delete" type="submit"
                                        onclick="return confirm('Delete this student?')">
                                    Delete
                                </button>
                            </form>
                        </div>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        {% else %}
        <div class="empty-state">
            <p>No students added yet. Use the form above to add your first student.</p>
        </div>
        {% endif %}
    </div>

</div>
</body>
</html>
"""


# Home page - View all students
@app.route("/")
def home():
    conn = get_db()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()

    return render_template_string(HTML, students=students, student=None)


# Add student
@app.route("/add", methods=["POST"])
def add_student():
    name = request.form["name"]
    email = request.form["email"]
    course = request.form["course"]

    conn = get_db()
    conn.execute(
        "INSERT INTO students (name, email, course) VALUES (?, ?, ?)",
        (name, email, course)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# Open edit form
@app.route("/edit/<int:student_id>")
def edit_student(student_id):
    conn = get_db()
    student = conn.execute(
        "SELECT * FROM students WHERE id = ?", (student_id,)
    ).fetchone()

    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()

    if student is None:
        return "Student not found", 404

    return render_template_string(HTML, students=students, student=student)


# Update student
@app.route("/update/<int:student_id>", methods=["POST"])
def update_student(student_id):
    name = request.form["name"]
    email = request.form["email"]
    course = request.form["course"]

    conn = get_db()
    conn.execute(
        "UPDATE students SET name=?, email=?, course=? WHERE id=?",
        (name, email, course, student_id)
    )
    conn.commit()
    conn.close()

    return redirect(url_for("home"))


# Delete student
@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?", (student_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("home"))


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000, debug=True)