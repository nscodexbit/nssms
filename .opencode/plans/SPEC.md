# Student Registration & Management System - Specification

## 1. Project Overview

**Project Name:** StudentHub - AI-Powered Student Registration & Management System

**Project Type:** Full-stack Web Application

**Core Functionality:** A modern web application where students register their information, the system automatically collects GPS location, stores data securely, and generates reports with QR codes for communication and sharing.

---

## 2. Technology Stack

### Backend
- **Framework:** Python Flask 3.x
- **Database:** SQLite (default) / PostgreSQL (production)
- **ORM:** SQLAlchemy with Flask-SQLAlchemy

### Frontend
- **HTML5, CSS3, JavaScript (ES6+)**
- **External Libraries:** Leaflet.js, QRCode.js, html2pdf

### Additional Libraries
- Pillow, ReportLab, qrcode, Werkzeug, Flask-Limiter, Flask-Login

---

## 3. Project Structure

```
student-registration-system/
├── backend/
│   ├── __init__.py
│   ├── app.py              # Main Flask application
│   ├── config.py           # Configuration settings
│   ├── models.py           # Database models
│   ├── routes/             # API routes
│   ├── services/           # QR/PDF generators
│   ├── utils/              # Validators, security
│   └── requirements.txt
├── frontend/
│   ├── index.html          # Registration page
│   ├── admin.html          # Admin dashboard
│   ├── profile.html        # Student profile
│   ├── css/                # Stylesheets
│   └── js/                 # JavaScript files
├── uploads/                # Image uploads
├── docker/                 # Docker configs
└── *.md                    # Documentation
```

---

## 4. Database Schema

### Students Table
- id, name, mobile, email, dob, photo_path, address, latitude, longitude, device_info, facebook_url, created_at, updated_at

### Admins Table
- id, username, password_hash, created_at

---

## 5. API Endpoints

### Auth: POST /api/auth/login, /logout, GET /check
### Students: POST/GET/PUT/DELETE /api/students, GET /search
### Exports: GET /export/csv, /excel, /pdf/<id>
### QR: GET /qr/vcard/<id>, /whatsapp/<id>, /location/<id>
### Public: GET /profile/<id>

---

## 6. QR Code Types

1. vCard - Contact info
2. WhatsApp - https://wa.me/NUMBER
3. Facebook - Profile URL
4. Install App - Download URL
5. Website Profile - /profile/{id}
6. Location - Google Maps URL

---

## 7. Security Features

- Session-based auth with Flask-Login
- Password hashing (bcrypt)
- Rate limiting (5/min login, 3/min register)
- File upload validation (jpg/png/gif, 5MB max)
- SQLAlchemy ORM (injection protection)
- CSRF protection

---

## 8. Deployment

### Local:
```bash
python -m venv venv
source venv/bin/activate
pip install -r backend/requirements.txt
export FLASK_APP=backend/app.py
flask run
```

### Docker: docker-compose up -d

---

## 9. Default Admin

- Username: admin
- Password: admin123
