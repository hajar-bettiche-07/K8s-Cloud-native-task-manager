import os
import socket
import time
from datetime import datetime, timezone

from dotenv import load_dotenv
from flask import Flask, flash, jsonify, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func, text
from sqlalchemy.exc import SQLAlchemyError

load_dotenv()  # charge .env en local ; sans effet si le fichier n'existe pas

STATUSES = ["To Do", "In Progress", "Done"]
PRIORITIES = ["Low", "Medium", "High"]
TITLE_MAX = 120
DESC_MAX = 1000


def build_database_uri():
    """Lit DATABASE_URL et force le driver psycopg (v3)."""
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise RuntimeError(
            "DATABASE_URL is not set. Copy .env.example to .env and edit it."
        )
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+psycopg://", 1)
    elif url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+psycopg://", 1)
    return url


app = Flask(__name__)
app.config.update(
    SQLALCHEMY_DATABASE_URI=build_database_uri(),
    SQLALCHEMY_TRACK_MODIFICATIONS=False,
    SQLALCHEMY_ENGINE_OPTIONS={"pool_pre_ping": True},
    SECRET_KEY=os.environ.get("SECRET_KEY", "dev-only-change-me"),
)
db = SQLAlchemy(app)


class Task(db.Model):
    __tablename__ = "tasks"

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(TITLE_MAX), nullable=False)
    description = db.Column(db.Text, nullable=True)
    status = db.Column(db.String(20), nullable=False, default="To Do", server_default="To Do")
    priority = db.Column(db.String(20), nullable=False, default="Medium", server_default="Medium")
    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )


def init_db():
    """Crée les tables. Réessaie si PostgreSQL n'est pas encore prêt.

    Le verrou advisory évite les conflits quand plusieurs workers/Pods
    démarrent en même temps.
    """
    retries = int(os.environ.get("DB_INIT_RETRIES", "10"))
    delay = float(os.environ.get("DB_INIT_DELAY", "3"))
    for attempt in range(1, retries + 1):
        try:
            with app.app_context():
                with db.engine.begin() as conn:
                    conn.execute(text("SELECT pg_advisory_xact_lock(748392)"))
                    db.metadata.create_all(bind=conn)
            app.logger.info("Database ready.")
            return
        except SQLAlchemyError as exc:
            app.logger.warning("Database not ready (%d/%d): %s", attempt, retries, exc)
            if attempt == retries:
                raise
            time.sleep(delay)


init_db()


@app.context_processor
def inject_globals():
    return {
        "hostname": socket.gethostname(),
        "statuses": STATUSES,
        "priorities": PRIORITIES,
    }


def read_form():
    return {
        "title": request.form.get("title", "").strip(),
        "description": request.form.get("description", "").strip(),
        "status": request.form.get("status", "To Do"),
        "priority": request.form.get("priority", "Medium"),
    }


def validate(data):
    errors = []
    if not data["title"]:
        errors.append("Title is required.")
    elif len(data["title"]) > TITLE_MAX:
        errors.append(f"Title must be at most {TITLE_MAX} characters.")
    if len(data["description"]) > DESC_MAX:
        errors.append(f"Description must be at most {DESC_MAX} characters.")
    if data["status"] not in STATUSES:
        errors.append("Invalid status.")
    if data["priority"] not in PRIORITIES:
        errors.append("Invalid priority.")
    return errors


@app.get("/")
def index():
    status_filter = request.args.get("status")
    if status_filter not in STATUSES:
        status_filter = None

    tasks, counts = [], {}
    try:
        query = db.select(Task).order_by(Task.created_at.desc(), Task.id.desc())
        if status_filter:
            query = query.where(Task.status == status_filter)
        tasks = db.session.scalars(query).all()
        counts = dict(
            db.session.execute(
                db.select(Task.status, func.count(Task.id)).group_by(Task.status)
            ).all()
        )
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Failed to load tasks")
        flash("Could not load tasks from the database.", "error")

    stats = {
        "total": sum(counts.values()),
        "todo": counts.get("To Do", 0),
        "in_progress": counts.get("In Progress", 0),
        "done": counts.get("Done", 0),
    }
    return render_template(
        "index.html", tasks=tasks, stats=stats, current_filter=status_filter
    )


@app.route("/tasks/new", methods=["GET", "POST"])
def new_task():
    if request.method == "POST":
        data = read_form()
        errors = validate(data)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template("task_form.html", form=data, mode="create"), 400

        task = Task(
            title=data["title"],
            description=data["description"] or None,
            status=data["status"],
            priority=data["priority"],
        )
        title = task.title
        try:
            db.session.add(task)
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Failed to create task")
            flash("Database error: the task could not be created.", "error")
            return render_template("task_form.html", form=data, mode="create"), 500

        flash(f'Task "{title}" created successfully.', "success")
        return redirect(url_for("index"))

    form = {"title": "", "description": "", "status": "To Do", "priority": "Medium"}
    return render_template("task_form.html", form=form, mode="create")


@app.route("/tasks/<int:task_id>/edit", methods=["GET", "POST"])
def edit_task(task_id):
    task = db.get_or_404(Task, task_id)

    if request.method == "POST":
        data = read_form()
        errors = validate(data)
        if errors:
            for error in errors:
                flash(error, "error")
            return render_template(
                "task_form.html", form=data, mode="edit", task_id=task_id
            ), 400

        try:
            task.title = data["title"]
            task.description = data["description"] or None
            task.status = data["status"]
            task.priority = data["priority"]
            db.session.commit()
        except SQLAlchemyError:
            db.session.rollback()
            app.logger.exception("Failed to update task %s", task_id)
            flash("Database error: the task could not be updated.", "error")
            return render_template(
                "task_form.html", form=data, mode="edit", task_id=task_id
            ), 500

        flash("Task updated successfully.", "success")
        return redirect(url_for("index"))

    form = {
        "title": task.title,
        "description": task.description or "",
        "status": task.status,
        "priority": task.priority,
    }
    return render_template("task_form.html", form=form, mode="edit", task_id=task_id)


@app.post("/tasks/<int:task_id>/delete")
def delete_task(task_id):
    task = db.get_or_404(Task, task_id)
    try:
        db.session.delete(task)
        db.session.commit()
        flash("Task deleted successfully.", "success")
    except SQLAlchemyError:
        db.session.rollback()
        app.logger.exception("Failed to delete task %s", task_id)
        flash("Database error: the task could not be deleted.", "error")
    return redirect(url_for("index"))


@app.get("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return jsonify(status="ok", database="up", pod=socket.gethostname()), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify(status="error", database="down"), 503


if __name__ == "__main__":
    app.run(
        host=os.environ.get("APP_HOST", "127.0.0.1"),
        port=int(os.environ.get("APP_PORT", "5000")),
        debug=os.environ.get("FLASK_DEBUG", "0") == "1",
    )