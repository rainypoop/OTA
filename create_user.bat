@echo off
set /p username="Enter username: "
set /p password="Enter password: "

call venv\Scripts\activate
python manage.py create_user -u %username% -p %password%
