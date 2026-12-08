from celery import Celery,Task
from controllers.config import REDIS_URL

celery_app = Celery(
    "task",
    broker=f"{REDIS_URL}/0",
    backend=f"{REDIS_URL}/0",
    include=["task"]
)

celery_app.conf.update(
    timezone="Asia/Kolkata",
    enable_utc=False,
)