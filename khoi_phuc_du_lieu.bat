@echo off
chcp 65001 >nul
cd /d "%~dp0"
call .venv\Scripts\activate.bat
echo Nap lai du lieu gia lap ve trang thai ban dau ...
python manage.py migrate --noinput
python manage.py seed_demo
pause
