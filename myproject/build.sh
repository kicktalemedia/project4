#!/usr/bin/env bash
set -o errexit

# Build Tailwind CSS with the project-local CLI before collecting Django static files.
npm install --no-audit --no-fund
npm run build:css

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
