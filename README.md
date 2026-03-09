# Student Registration & Management System

AI-Powered full-stack web application for student registration with GPS location capture, QR code generation, and comprehensive admin dashboard.

## Features

- **Student Registration** - Complete form with automatic GPS location capture
- **QR Codes** - vCard, WhatsApp, Location, Profile, Facebook, Install App
- **Admin Dashboard** - Manage students, view on map, search, export
- **PDF Reports** - Generate printable student reports
- **Multiple Export Formats** - CSV, Excel, PDF

## Quick Start (Local)

```bash
# Clone and setup
cd student-registration-system
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r backend/requirements.txt

# Run
mkdir -p uploads qr_codes
python -m flask run
```

Visit http://localhost:5000

## Admin Access

- URL: /admin.html
- Username: admin
- Password: admin123

## Tech Stack

- **Backend:** Python Flask, SQLAlchemy
- **Frontend:** HTML, CSS, JavaScript
- **Database:** SQLite (dev), PostgreSQL (prod)
- **Maps:** Leaflet.js
- **QR:** Python qrcode
- **PDF:** ReportLab

## Project Structure

```
├── backend/
│   ├── app.py           # Main Flask application
│   ├── models.py        # Database models
│   ├── routes/          # API endpoints
│   └── services/        # QR, PDF generators
├── frontend/
│   ├── index.html       # Registration page
│   ├── admin.html       # Admin dashboard
│   ├── profile.html     # Student profile
│   └── js/              # JavaScript files
├── docker/              # Docker configs
└── *.md                 # Documentation
```

## Deployment

- [Docker](DEPLOY_DOCKER.md)
- [VPS](DEPLOY_VPS.md)
- [Cloud](DEPLOY_CLOUD.md)

## License

MIT
