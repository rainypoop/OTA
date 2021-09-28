@echo off
if exist venv\ (
  echo venv already exists
  python manage.py create_db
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