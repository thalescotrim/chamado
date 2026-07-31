@echo off
if not exist .venv (
  py -m venv .venv
)
call .venv\Scripts\activate
pip install -r requirements.txt
if not exist .env copy .env.example .env
waitress-serve --host=0.0.0.0 --port=5000 start:app
pause
