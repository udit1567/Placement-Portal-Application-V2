#!/usr/bin/env bash
# Render free tier has no background workers, so Celery (worker + beat)
# runs alongside Gunicorn inside the single web service.
set -e

celery -A celery_worker.celery_app worker -B --loglevel=info --concurrency=1 &

exec gunicorn app:app --bind 0.0.0.0:${PORT:-5000} --workers 2 --timeout 120
