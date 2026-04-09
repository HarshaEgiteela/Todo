from flask import Flask, render_template, request, redirect
import mysql.connector
from datetime import date
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# ✅ Secure DB connection
db = mysql.connector.connect(
    host=os.getenv("DB_HOST"),
    user=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    database=os.getenv("DB_NAME")
)

# ✅ Home Page - Show All Tasks
@app.route("/")
def index():
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM tasks ORDER BY due_date ASC")
    tasks = cursor.fetchall()
    cursor.close()
    return render_template("index.html", tasks=tasks)

# ✅ Add Task
@app.route("/add", methods=["GET", "POST"])
def add_task():
    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        due_date = request.form["due_date"]

        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO tasks (title, description, due_date) VALUES (%s, %s, %s)",
            (title, description, due_date),
        )
        db.commit()
        cursor.close()
        return redirect("/")

    return render_template("add.html", current_date=date.today().isoformat())

# ✅ Edit Task
@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_task(id):
    cursor = db.cursor(dictionary=True)

    if request.method == "POST":
        title = request.form["title"]
        description = request.form["description"]
        due_date = request.form["due_date"]

        cursor.execute(
            "UPDATE tasks SET title=%s, description=%s, due_date=%s WHERE id=%s",
            (title, description, due_date, id),
        )
        db.commit()
        cursor.close()
        return redirect("/")

    cursor.execute("SELECT * FROM tasks WHERE id = %s", (id,))
    task = cursor.fetchone()
    cursor.close()
    return render_template("edit.html", task=task, current_date=date.today().isoformat())

# ✅ Delete Task
@app.route("/delete/<int:id>")
def delete_task(id):
    cursor = db.cursor()
    cursor.execute("DELETE FROM tasks WHERE id = %s", (id,))
    db.commit()
    cursor.close()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
