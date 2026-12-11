"""QR Roll Call - a simple attendance system.
Teacher: types a class name and shows the QR code.
Student: scans the QR code, types name + student ID, and checks in."""
import csv, io, socket, sqlite3
from datetime import datetime

import qrcode
from flask import Flask, Response, redirect, render_template, request, send_file, url_for

app = Flask(__name__)
DATABASE = "attendance.db"  # created automatically


def get_lan_ip():
    """Find this laptop's Wi-Fi IP address, so phones can open the QR link."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no data is sent; this just picks the network
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


LAN_IP = get_lan_ip()


def get_db():
    """Open the database and make sure the two tables exist."""
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row  # read columns by name, e.g. row["name"]
    db.execute("""CREATE TABLE IF NOT EXISTS classes (
        name TEXT PRIMARY KEY,
        created_at TEXT NOT NULL)""")
    db.execute("""CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        class_name TEXT NOT NULL,
        student_id TEXT NOT NULL,
        name TEXT NOT NULL,
        time TEXT NOT NULL,
        UNIQUE (class_name, student_id))""")
    return db


def class_exists(db, class_name):
    return db.execute("SELECT 1 FROM classes WHERE name = ?", (class_name,)).fetchone() is not None


def not_found():
    """Friendly 'page not found' page."""
    return render_template("404.html"), 404


def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def checkin_link(class_name):
    """The address inside the QR code, e.g. http://192.168.1.20:5000/checkin/Python"""
    return f"http://{LAN_IP}:5000" + url_for("checkin", class_name=class_name)


@app.route("/", methods=["GET", "POST"])
def index():
    """Home page: create a class, and see the list of classes with their attendance count."""
    db = get_db()
    error = None
    if request.method == "POST":
        class_name = request.form.get("class_name", "").strip()
        if not class_name:
            error = "Please type a class name."
        elif len(class_name) > 60:
            error = "The class name is too long (60 characters max)."
        elif class_exists(db, class_name):
            # Same name = open the class that already exists (its list continues)
            db.close()
            return redirect(url_for("class_page", class_name=class_name))
        else:
            db.execute("INSERT INTO classes (name, created_at) VALUES (?, ?)", (class_name, now_text()))
            db.commit()
            db.close()
            return redirect(url_for("class_page", class_name=class_name))

    classes = db.execute("""
        SELECT classes.name, classes.created_at, COUNT(attendance.id) AS present
        FROM classes LEFT JOIN attendance ON attendance.class_name = classes.name
        GROUP BY classes.name
        ORDER BY classes.created_at DESC""").fetchall()
    db.close()
    return render_template("index.html", classes=classes, error=error)


@app.route("/class/<class_name>")
def class_page(class_name):
    """Teacher page: big QR code, the link, and the list of students who checked in."""
    db = get_db()
    if not class_exists(db, class_name):
        db.close()
        return not_found()
    students = db.execute("SELECT * FROM attendance WHERE class_name = ? ORDER BY id", (class_name,)).fetchall()
    db.close()
    today = datetime.now().strftime("%A, %d %B %Y")  # e.g. "Friday, 11 December 2026" (for display)
    return render_template("class.html", class_name=class_name, students=students, link=checkin_link(class_name), today=today)


@app.route("/class/<class_name>/qr.png")
def qr_image(class_name):
    """Make a QR code picture that contains the check-in link."""
    db = get_db()
    exists = class_exists(db, class_name)
    db.close()
    if not exists:
        return not_found()
    buffer = io.BytesIO()
    qrcode.make(checkin_link(class_name)).save(buffer, format="PNG")
    buffer.seek(0)
    return send_file(buffer, mimetype="image/png")


@app.route("/checkin/<class_name>", methods=["GET", "POST"])
def checkin(class_name):
    """Student page: show the form (GET), then save the attendance (POST)."""
    db = get_db()
    exists = class_exists(db, class_name)
    db.close()
    if not exists:
        return not_found()

    if request.method == "GET":
        return render_template("checkin.html", class_name=class_name)

    student_id = request.form.get("student_id", "").strip()
    name = request.form.get("name", "").strip()
    if not student_id or not name:
        # Show the form again with a warning
        return render_template("checkin.html", class_name=class_name, name=name, student_id=student_id,
                               error="Please type your name and student ID."), 400
    if len(student_id) > 30 or len(name) > 60:
        return render_template("checkin.html", class_name=class_name, name=name, student_id=student_id,
                               error="Your name or student ID is too long."), 400

    db = get_db()
    try:
        db.execute("INSERT INTO attendance (class_name, student_id, name, time) VALUES (?, ?, ?, ?)",
                   (class_name, student_id, name, now_text()))
        db.commit()
        message, ok = f"Thank you, {name}! You are checked in.", True
    except sqlite3.IntegrityError:
        # The UNIQUE rule stopped a second row for the same student ID in this class
        message, ok = f"Student ID {student_id} is already checked in for this class.", False
    db.close()
    return render_template("done.html", message=message, ok=ok, class_name=class_name)


@app.route("/class/<class_name>/csv")
def download_csv(class_name):
    """Download the attendance list of one class as a CSV file."""
    db = get_db()
    if not class_exists(db, class_name):
        db.close()
        return not_found()
    students = db.execute("SELECT * FROM attendance WHERE class_name = ? ORDER BY id", (class_name,)).fetchall()
    db.close()
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["class_name", "student_id", "name", "time"])
    for s in students:
        writer.writerow([s["class_name"], s["student_id"], s["name"], s["time"]])
    # utf-8-sig helps Excel show Japanese names correctly
    return Response(output.getvalue().encode("utf-8-sig"), mimetype="text/csv",
                    headers={"Content-Disposition": "attachment; filename=attendance.csv"})


@app.errorhandler(404)
def page_not_found(error):
    return not_found()


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print(f"  Open this on your laptop:  http://{LAN_IP}:5000")
    print("=" * 60 + "\n")
    app.run(host="0.0.0.0", port=5000, debug=True)
