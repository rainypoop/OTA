@echo off

echo Pulling latest repo updates
git pull origin
echo Done!
echo.

echo Installing requirements
call venv\Scripts\activate
pip install -r requirements.txt
echo Done!
echo.

echo Migrating to latest db version
manage.py migrate_db
echo Done!