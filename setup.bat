@echo off
if exist venv\ (
  echo venv already exists
) else (
  echo Creating virtualenv venv
  python -m venv venv
  echo venv created
  echo.
  update.bat
  echo.

  echo Creating the configuration file
  call venv\Scripts\activate
  python manage.py setup_config

  echo Edit the configuraion file in ./src/settings.toml
  echo Press any key to exit . . .
  pause>nul
  exit
)