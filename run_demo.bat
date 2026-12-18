@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo === KHCN Workspace - chay demo (Python/Django + SQLite) ===
if not exist .venv (
  echo [1/4] Tao moi truong ao Python .venv ...
  py -3 -m venv .venv 2>nul || python -m venv .venv
)
call .venv\Scripts\activate.bat
echo [2/4] Cai thu vien - lan dau mat vai phut ...
python -m pip install -q --upgrade pip
pip install -q -r requirements.txt
echo [3/4] Tao / cap nhat co so du lieu db.sqlite3 ...
python manage.py migrate --noinput
if not exist .seeded (
  python manage.py seed_demo && echo ok> .seeded
)
echo [4/4] Khoi dong server: http://127.0.0.1:8000  - nhan Ctrl+C de dung
echo Tai khoan: cv.ha / 123456  -  quan tri: admin / 123456 tai /quan-tri/
start "" http://127.0.0.1:8000/
python manage.py runserver 127.0.0.1:8000
pause
