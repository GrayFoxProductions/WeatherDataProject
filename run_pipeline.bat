@echo off
cd /d C:\Users\pc\weather-data-pipeline
call .venv\Scripts\activate.bat
python src\run_pipeline.py
