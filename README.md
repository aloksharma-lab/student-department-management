# Student & Department Management System

Full-stack Django REST API (`StudentManagementProject`) and separate Django browser client (`StudentManagementClient`) backed by MySQL (`student_management_db`).

## Run Backend

`cd backend && source .venv/bin/activate && python manage.py migrate && python manage.py runserver 127.0.0.1:8000`

## Run Client

`cd client && python3 -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt && python manage.py runserver 127.0.0.1:8001`
