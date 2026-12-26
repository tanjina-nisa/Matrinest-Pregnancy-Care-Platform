#!/usr/bin/env bash
# Render build command: installs dependencies, collects static files, migrates.
set -o errexit
pip install -r requirements.txt
python manage.py collectstatic --noinput
python manage.py migrate
