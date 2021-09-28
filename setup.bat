@echo off
if exist venv\ (
  echo venv already exists
  call venv\Scripts\activate

  echo.
  echo Attempting to create the database
  python manage.py create_db

  echo.
  echo Migrating to latest db version
  python manage.py migrate_db
  echo Done!

  echo.
  echo Press any key to exit . . .
  pause>nul
  exit
) else (
  echo Creating virtualenv venv
  python -m venv venv
  echo venv created
  echo.
  echo Installing requirements
  call venv\Scripts\activate
  pip install -r requirements.txt
  echo Done!
  echo.

  echo Creating the configuration file
  call venv\Scripts\activate
  python manage.py setup_config

  echo Edit the configuration file in ./src/settings.toml and re-run setup.bat
  echo Press any key to exit . . .
  pause>nul
  exit
)