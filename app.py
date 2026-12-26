

from flask import Flask, jsonify, render_template, request, redirect

import sqlite3
import json

app = Flask(__name__)

DATABASE = "smartbank.db"


# Database connection
def get_db():
    conn = sqlite3.connect(DATABASE)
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


# Home page
@app.route('/')
def home():
    return render_template('index.html')


# Dashboard page
@app.route('/dashboard')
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
def update_status(req_id, new_status):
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
    return jsonify({
        "services": [
            "Mobile Number Update",
            "New Bank Account",
            "Aadhaar Linking",
            "PAN Card Linking",
            "ATM / Debit Card"
        ]
    })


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

    allowed_services = [
        "Mobile Number Update",
        "New Bank Account",
        "Aadhaar Linking",
        "PAN Card Linking",
        "ATM / Debit Card"
    ]

    if service_type not in allowed_services:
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


if __name__ == '__main__':
    create_table()
    app.run(debug=True)
