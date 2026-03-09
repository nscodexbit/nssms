# Running the Student Registration System Locally

## Prerequisites

- Python 3.11 or higher
- pip (Python package manager)

## Quick Start

### 1. Clone and Setup

```bash
# Navigate to project directory
cd student-registration-system

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Linux/Mac:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r backend/requirements.txt
```

### 2. Run the Application

```bash
# Set environment variables (optional for development)
export FLASK_APP=backend.app
export FLASK_ENV=development

# Create uploads directory
mkdir -p uploads qr_codes

# Run the server
python -m flask run
```

The application will start at `http://localhost:5000`

### 3. Access the Application

- **Registration Page:** http://localhost:5000
- **Admin Dashboard:** http://localhost:5000/admin.html
- **Default Admin Credentials:**
  - Username: `admin`
  - Password: `admin123`

## Development Mode Features

- Auto-reload on code changes
- Detailed error messages
- Debug logging

## Troubleshooting

### Port Already in Use

```bash
# Find and kill process on port 5000
# Linux/Mac:
lsof -ti:5000 | xargs kill -9
# Windows:
netstat -ano | findstr :5000
```

### Database Issues

```bash
# Delete database file to reset
rm students.db

# Recreate (will be done automatically on next run)
```

### Permission Issues

```bash
# Fix uploads directory permissions
chmod 755 uploads
chmod 755 qr_codes
```

## Environment Variables

Create a `.env` file:

```bash
SECRET_KEY=your-secret-key
DATABASE_URL=sqlite:///students.db
FLASK_ENV=development
UPLOAD_FOLDER=uploads
```
