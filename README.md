# SmartBank – Smart Banking Service Assistance System

A full-stack web application built with **Python Flask, SQLite3, HTML5, CSS3, and JavaScript** to simplify banking service requests and document verification.

## Features

- **Step-by-Step User Flow:** Customer registration followed by dynamic banking service selection.
- **Document Checklists:** Displays required documents based on the selected banking service.
- **Asynchronous Submissions:** Uses JavaScript Fetch API (`async/await`) to submit application forms without page reloads.
- **Admin Dashboard:** Interactive staff dashboard (`/dashboard`) to review requests and update statuses (**Approve / Reject**).

- **Admin Login:** Session-based login with a hashed password protects the dashboard.

## Tests

```bash
python -m pytest
```

## Tech Stack

- **Frontend:** HTML5, CSS3, JavaScript (ES6+)
- **Backend:** Python, Flask, Jinja2
- **Database:** SQLite3

## How to Run Locally

1. Clone the repository:

   ```bash
   git clone https://github.com/vineeshathammanaboina-png/smartbank-system.git
   ```

2. Navigate to the project directory:

   ```bash
   cd smartbank-system
   ```

3. Install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create an admin password hash, set the variables, and run:

   ```bash
   python make_hash.py
   ```

   PowerShell:

   ```powershell
   $env:ADMIN_USERNAME="admin"
   $env:ADMIN_PASSWORD_HASH='paste-hash-here'
   python app.py
   ```

   macOS or Linux:

   ```bash
   export ADMIN_USERNAME=admin
   export ADMIN_PASSWORD_HASH='paste-hash-here'
   python app.py
   ```

5. Open your browser and visit:

   `http://127.0.0.1:5000`

---

**Note:** SmartBank is an educational project and is not an official banking application.
