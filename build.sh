#!/usr/bin/env bash
# Build do Render: instala, junta CSS/JS, aplica migrations e cria os dados de demo.
set -o errexit

pip install --upgrade pip
pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate --no-input
python manage.py seed
