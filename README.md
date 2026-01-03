# Momentum - Learning Management System

## Project Structure

```
momentum/
├── backend/                 # Django Backend
│   ├── momentum/           # Django project settings
│   ├── core/               # Main application
│   ├── manage.py           # Django management script
│   ├── requirements.txt    # Python dependencies
│   └── db.sqlite3          # SQLite database
│
├── frontend/               # Frontend Templates & Static Files
│   ├── templates/          # HTML templates
│   └── static/             # CSS, JS, images
│
└── README.md              # This file
```

## Setup Instructions

### Backend Setup
```bash
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### PythonAnywhere Deployment
- Upload `backend/` folder contents to PythonAnywhere
- Upload `frontend/` folder to PythonAnywhere
- Use `momentum/production_settings.py` for production
- Configure MySQL database: `momentumbd$momentumbd`

## Features
- JWT Authentication
- ML Tracker
- LeetCode Tracker  
- Notes System
- Admin Panel
- YouTube Video Integration