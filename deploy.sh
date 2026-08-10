#!/bin/bash
set -e

cd /home/gomoro/Hall

echo "==> Pulling latest code from GitHub"
git pull

echo "==> Installing dependencies"
pip install -r requirements.txt

echo "==> Applying migrations"
cd project
python manage.py migrate

echo "==> Collecting static files"
python manage.py collectstatic --noinput

echo "==> Done. Now click 'Reload' in the PythonAnywhere Web tab."
