

from flask import Flask, jsonify, render_template, request, redirect

import json
import os
import secrets
import sqlite3
from functools import wraps

from flask import abort, session, url_for
from werkzeug.security import check_password_hash

app = Flask(__name__)

app.config.update(
    # Set SECRET_KEY in production; the random fallback logs admins out on restart
    SECRET_KEY=os.environ.get("SECRET_KEY") or secrets.token_hex(32),
    DATABASE=os.environ.get("DATABASE", "smartbank.db"),
    ADMIN_USERNAME=os.environ.get("ADMIN_USERNAME"),
    ADMIN_PASSWORD_HASH=os.environ.get("ADMIN_PASSWORD_HASH"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

ALLOWED_SERVICES = [
    "Mobile Number Update",
    "New Bank Account",
    "Aadhaar Linking",
    "PAN Card Linking",
    "ATM / Debit Card",
    "Passbook Services",
]


# Database connection
def get_db():
    conn = sqlite3.connect(app.config["DATABASE"])
    conn.row_factory = sqlite3.Row
    return conn


# Create database table
def create_table():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            service_type TEXT NOT NULL,
            details TEXT,
            status TEXT DEFAULT 'Pending'
        )
    """)

    conn.commit()
    conn.close()


def csrf_token():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    return session["csrf_token"]


app.jinja_env.globals["csrf_token"] = csrf_token


def check_csrf():
    expected = session.get("csrf_token", "")
    sent = request.form.get("csrf_token", "")
    if not expected or not secrets.compare_digest(sent.encode(), expected.encode()):
        abort(400)


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        check_csrf()
        username = app.config["ADMIN_USERNAME"]
        password_hash = app.config["ADMIN_PASSWORD_HASH"]
        if (username and password_hash
                and request.form.get("username") == username
                and check_password_hash(password_hash, request.form.get("password", ""))):
            session.clear()
            session["is_admin"] = True
            return redirect(url_for("dashboard"))
        error = "Invalid username or password."
    return render_template('login.html', error=error), 401 if error else 200


@app.route('/logout', methods=['POST'])
def logout():
    check_csrf()
    session.clear()
    return redirect(url_for("login"))


# Home page
@app.route('/')
def home():
    return render_template('index.html')


# Dashboard page
@app.route('/dashboard')
@login_required
def dashboard():
    conn = get_db()
    rows = conn.execute("SELECT * FROM requests ORDER BY id DESC").fetchall()
    conn.close()

    formatted_requests = []
    for row in rows:
        req_dict = dict(row)
        try:
            details_obj = json.loads(req_dict["details"])
            clean_text = ", ".join([
                f"{k.replace('_', ' ').title()}: {v}"
                for k, v in details_obj.items() if v
            ])
            req_dict["clean_details"] = clean_text
        except Exception:
            req_dict["clean_details"] = req_dict["details"]
        formatted_requests.append(req_dict)

    return render_template('dashboard.html', requests=formatted_requests)


@app.route('/update_status/<int:req_id>/<string:new_status>', methods=['POST'])
@login_required
def update_status(req_id, new_status):
    check_csrf()
    if new_status in ["Approved", "Rejected"]:
        conn = get_db()
        conn.execute(
            "UPDATE requests SET status = ? WHERE id = ?",
            (new_status, req_id)
        )
        conn.commit()
        conn.close()

    return redirect('/dashboard')

# Services API
@app.route('/services')
def get_services():
    return jsonify({"services": ALLOWED_SERVICES})


# Submit sample form
@app.route('/submit', methods=['POST'])
def submit_request():
    data = request.get_json(silent=True) or {}

    customer_name = str(data.get('customer_name', '')).strip()
    service_type = str(data.get('service_type', '')).strip()
    details = str(data.get('details', '')).strip()

    if not customer_name or not service_type:
        return jsonify({
            "success": False,
            "message": "Customer name and service type are required."
        }), 400

    if service_type not in ALLOWED_SERVICES:
        return jsonify({
            "success": False,
            "message": "Invalid service type."
        }), 400

    conn = get_db()

    conn.execute("""
        INSERT INTO requests
        (customer_name, service_type, details, status)
        VALUES (?, ?, ?, 'Pending')
    """, (customer_name, service_type, details))

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Sample request submitted successfully!"
    })


create_table()

if __name__ == '__main__':
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
