"""Harbor View Clinic: a deliberately vulnerable patient portal (IDOR)."""
import os
import secrets
from datetime import date, timedelta
from functools import wraps

from flask import Flask, abort, redirect, render_template, request, session, url_for

from records import DOCTORS, PATIENTS, PLAYER_CHART, REPORTS

USERNAME, PASSWORD = "maya.ellison", "harbor-demo"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

# (earliest day from today, time, title, doctor, place). Weekends roll to Monday.
APPOINTMENTS = [
    (1, "9:20 am", "Blood draw", "Nurse team", "Lab, ground floor"),
    (5, "2:00 pm", "Iron follow-up", "Dr. Helen Marsh", "Room 4"),
    (10, "11:40 am", "Hematology consult", "Dr. Ruth Calloway", "Eastgate Hospital"),
]


@app.template_filter("day")
def format_day(value):
    return f"{value.day} {value:%B %Y}"


@app.context_processor
def shell():
    return {"signed_in": session.get("chart") == PLAYER_CHART, "player": PATIENTS[PLAYER_CHART][0]}


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("chart") != PLAYER_CHART:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def calendar_strip():
    """The next 14 days, always counted from today so visits never look stale."""
    today = date.today()
    visits = {}
    for offset, time, title, doctor, place in APPOINTMENTS:
        when = today + timedelta(days=offset)
        while when.weekday() >= 5:
            when += timedelta(days=1)
        visits[when] = dict(time=time, title=title, doctor=doctor, place=place)
    days = [today + timedelta(days=i) for i in range(14)]
    return [dict(date=d, today=d == today, weekend=d.weekday() >= 5, visit=visits.get(d)) for d in days]


@app.get("/")
def index():
    return redirect(url_for("dashboard" if session.get("chart") else "login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    failed = False
    if request.method == "POST":
        if request.form.get("username", "").strip() == USERNAME and request.form.get("password") == PASSWORD:
            session["chart"] = PLAYER_CHART
            return redirect(url_for("dashboard"))
        failed = True
    page = render_template("login.html", username=USERNAME, password=PASSWORD, failed=failed)
    return page, 401 if failed else 200


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.get("/dashboard")
@login_required
def dashboard():
    mine = [r for r in REPORTS.values() if r["chart"] == PLAYER_CHART]
    return render_template("dashboard.html", days=calendar_strip(), reports=mine[::-1], me=mine[0])


@app.get("/report/<token>")
def report(token):
    # INTENTIONALLY VULNERABLE: any valid token is served, whoever is asking.
    # The fix is to require a session and check found["chart"] == session["chart"].
    found = REPORTS.get(token.lower())
    if found is None:
        abort(404)
    return render_template("report.html", r=found)


@app.get("/letters/referral")
@login_required
def letter():
    return render_template("letter.html", me=REPORTS[next(iter(REPORTS))])


@app.get("/staff/directory")
@login_required
def directory():
    return render_template("directory.html", doctors=DOCTORS)


@app.errorhandler(404)
def not_found(_):
    return render_template("404.html", is_report=request.path.startswith("/report/")), 404


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 8001)))
