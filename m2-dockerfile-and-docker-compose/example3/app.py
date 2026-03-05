from flask import Flask, jsonify, request
from flask_restx import Api, Resource, fields
import psycopg2
import os
import time

app = Flask(__name__)
api = Api(
    app,
    version="1.0",
    title="Task API",
    description="A simple task-list API backed by PostgreSQL",
)

ns = api.namespace("tasks", description="Task operations")

task_input = api.model("TaskInput", {
    "title": fields.String(required=True, description="The task title"),
})

task_model = api.model("Task", {
    "id": fields.Integer(description="The task ID"),
    "title": fields.String(description="The task title"),
    "done": fields.Boolean(description="Whether the task is complete"),
})


def get_db_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        database=os.environ["DB_NAME"],
        user=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
    )


def init_db():
    """Wait for the database to be ready, then create the table."""
    retries = 10
    while retries > 0:
        try:
            conn = get_db_connection()
            cur = conn.cursor()
            cur.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id SERIAL PRIMARY KEY,
                    title TEXT NOT NULL,
                    done BOOLEAN DEFAULT FALSE
                )
            """)
            conn.commit()
            cur.close()
            conn.close()
            print("Database initialized.")
            return
        except Exception as e:
            retries -= 1
            print(f"Database not ready, retrying... ({retries} left) — {e}", flush=True)
            time.sleep(2)
    raise Exception("Could not connect to the database")


@ns.route("/")
class TaskList(Resource):
    @ns.marshal_list_with(task_model)
    def get(self):
        """List all tasks"""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT id, title, done FROM tasks ORDER BY id")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return [{"id": r[0], "title": r[1], "done": r[2]} for r in rows]

    @ns.expect(task_input, validate=True)
    @ns.marshal_with(task_model, code=201)
    def post(self):
        """Create a new task"""
        title = api.payload["title"]
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO tasks (title) VALUES (%s) RETURNING id, title, done", (title,))
        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        return {"id": row[0], "title": row[1], "done": row[2]}, 201


@ns.route("/<int:task_id>")
@ns.param("task_id", "The task identifier")
class TaskToggle(Resource):
    @ns.marshal_with(task_model)
    @ns.response(404, "Task not found")
    def patch(self, task_id):
        """Toggle a task's done status"""
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute(
            "UPDATE tasks SET done = NOT done WHERE id = %s RETURNING id, title, done",
            (task_id,),
        )
        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()
        if row is None:
            api.abort(404, "Task not found")
        return {"id": row[0], "title": row[1], "done": row[2]}


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
