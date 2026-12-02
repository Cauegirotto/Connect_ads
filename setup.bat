@echo off
REM ConnectAds - setup rapido (Windows). Rode dentro da pasta do projeto.
if not exist venv python -m venv venv
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
if exist db.sqlite3 del db.sqlite3
python manage.py makemigrations
python manage.py migrate
python manage.py seed
echo.
echo Pronto! Agora rode:  python manage.py runserver
