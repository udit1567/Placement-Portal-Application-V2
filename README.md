# Placement Portal Application - V2

The **Placement Portal Application (PPA)** is a web-based platform designed to simplify and automate the campus recruitment process for educational institutes. It provides a centralized system where **Admins**, **Companies**, and **Students** can efficiently manage placement activities. The platform allows administrators to approve companies and placement drives, companies to create recruitment drives and manage applications, and students to apply for eligible opportunities while tracking their application status. Built using **Flask**, **Vue.js**, **SQLite**, **Redis**, and **Celery**, the application offers a secure, role-based, and streamlined placement management system, eliminating the need for manual coordination through spreadsheets and emails.

## Tech Stack

- **Backend:** Flask
- **Frontend:** Vue.js
- **Database:** SQLite
- **Caching:** Redis
- **Background Jobs:** Celery + Redis
- **Email Testing:** MailHog
- **Styling:** Bootstrap

---

# Running the Application

## Backend Setup

1. Navigate to the backend directory:

```bash
cd Backend
```

2. Create a virtual environment:

```bash
python -m venv env
```

3. Activate the virtual environment.

**Linux/macOS**

```bash
source env/bin/activate
```

**Windows**

```bash
env\Scripts\activate
```

4. Install the required dependencies:

```bash
pip install -r requirements.txt
```

5. Start the Flask server:

```bash
python app.py
```

---

## Start Redis Server

Open a new terminal and run:

```bash
redis-server
```

---

## Start Celery Worker

Open a new terminal.

Navigate to the backend directory:

```bash
cd Backend
```

Activate the virtual environment:

**Linux/macOS**

```bash
source env/bin/activate
```

**Windows**

```bash
env\Scripts\activate
```

Start the Celery worker with Celery Beat:

```bash
celery -a celery_worker:celery_app worker --beat --loglevel=info
```

---

## Start MailHog

Open a new terminal and run:

```bash
mailhog
```

MailHog Web UI:

```
http://localhost:8025
```