@echo off
python -m venv .venv
call .venv\Scripts\activate.bat
pip install -r requirements.txt
python reddit_poster.py posts/image_post.json
pause
