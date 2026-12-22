import logging
import os
from datetime import date

import psycopg2
from flask import Flask, flash, redirect, render_template, request, url_for

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or os.urandom(24)

SCHEMA_FILE = os.path.join(os.path.dirname(__file__), "schema.sql")

# Sortable columns: URL key -> (SQL column, flip direction?).
# Age is derived from date_of_birth, so "age ascending" means "date of birth descending".
SORT_COLUMNS = {
    "name": ("name", False),
    "city": ("city", False),
    "date_of_birth": ("date_of_birth", False),
    "age": ("date_of_birth", True),
    "age_range": ("date_of_birth", True),
}

_schema_ready = False


def db_configured():
    return bool(os.environ.get("DB_HOST"))


def get_connection():
    return psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ.get("DB_PORT", "5432"),
        dbname=os.environ.get("DB_NAME"),
        user=os.environ.get("DB_USER"),
        password=os.environ.get("DB_PASSWORD"),
        connect_timeout=5,
    )


def ensure_schema(conn):
    """Run schema.sql once per process (the file is safe to re-run)."""
    global _schema_ready
    if not _schema_ready:
        with open(SCHEMA_FILE) as f, conn.cursor() as cur:
            cur.execute(f.read())
        conn.commit()
        _schema_ready = True


def calculate_age(dob, today=None):
    today = today or date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


def age_range(age):
    if age < 18:
        return "Under 18"
    if age < 30:
        return "18-29"
    if age < 45:
        return "30-44"
    if age < 60:
        return "45-59"
    return "60+"


def fetch_people(sort, direction):
    column, flip = SORT_COLUMNS[sort]
    descending = (direction == "desc") != flip
    # Column and direction come only from the whitelist above, never from user input.
    query = f"SELECT id, name, city, date_of_birth FROM people ORDER BY {column} {'DESC' if descending else 'ASC'}, id"
    with get_connection() as conn:
        ensure_schema(conn)
        with conn.cursor() as cur:
            cur.execute(query)
            rows = cur.fetchall()
    conn.close()

    people = []
    for id_, name, city, dob in rows:
        age = calculate_age(dob)
        people.append({"id": id_, "name": name, "city": city, "date_of_birth": dob,
                       "age": age, "age_range": age_range(age)})
    return people


@app.route("/")
def index():
    if not db_configured():
        return render_template("index.html", welcome=True)

    sort = request.args.get("sort", "name")
    if sort not in SORT_COLUMNS:
        sort = "name"
    direction = "desc" if request.args.get("dir") == "desc" else "asc"

    try:
        people = fetch_people(sort, direction)
    except Exception:
        log.exception("Database connection failed")
        return render_template("index.html", db_error=True), 500

    return render_template("index.html", people=people, sort=sort, direction=direction,
                           today=date.today().isoformat())


@app.route("/add", methods=["POST"])
def add_person():
    if not db_configured():
        return redirect(url_for("index"))

    name = request.form.get("name", "").strip()
    city = request.form.get("city", "").strip()
    dob_text = request.form.get("date_of_birth", "").strip()

    try:
        dob = date.fromisoformat(dob_text)
    except ValueError:
        dob = None

    if not name or not city or dob is None:
        flash("All fields are required.", "danger")
    elif len(name) > 100 or len(city) > 100:
        flash("Name and city must be 100 characters or fewer.", "danger")
    elif dob > date.today():
        flash("Date of birth cannot be in the future.", "danger")
    else:
        try:
            with get_connection() as conn:
                ensure_schema(conn)
                with conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO people (name, city, date_of_birth) VALUES (%s, %s, %s)",
                        (name, city, dob),
                    )
            conn.close()
            flash(f"Added {name}.", "success")
        except Exception:
            log.exception("Database connection failed")
            flash("Database connection failed", "danger")

    return redirect(url_for("index"))


@app.route("/delete/<int:person_id>", methods=["POST"])
def delete_person(person_id):
    if not db_configured():
        return redirect(url_for("index"))

    try:
        with get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("DELETE FROM people WHERE id = %s", (person_id,))
        conn.close()
        flash("Person deleted.", "success")
    except Exception:
        log.exception("Database connection failed")
        flash("Database connection failed", "danger")

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "8080")))
