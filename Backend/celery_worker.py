from celery import Celery, Task
from celery.schedules import crontab
from datetime import timedelta
from app import app 
celery_app = Celery('task', broker='redis://localhost:6379/0', backend='redis://localhost:6379/0', include=['task'])

celery_app.conf.update(
    timezone='Asia/Kolkata',
    enable_utc=False,
) 

class FlaskTask(Task):
    def __call__(self, *args, **kwargs):
        with app.app_context():
            return self.run(*args, **kwargs)
        

celery_app.Task = FlaskTask


celery_app.conf.beat_schedule = {
    'send_daily_reminders': {
        'task': 'send_remainder_email',
    # 'schedule': crontab(minute=1),  # Every day at 9:00 AM
    'schedule': timedelta(seconds=60),   # Every 2 seconds
    },
    'send_monthly_reports': {
        'task': 'send_monthly_report_email',
        # 'schedule': crontab(day_of_month=1, hour=10, minute=0),  # On the 1st of every month at 10:00 AM
        'schedule': timedelta(seconds=120),  # Every 5 seconds
    },
}