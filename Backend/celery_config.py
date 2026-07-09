from celery import Celery,Task

celery_app = Celery(
    "task",
    broker="redis://localhost:6379/0",
    backend="redis://localhost:6379/0",
    include=["task"]
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=False,
)