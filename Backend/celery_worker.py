from celery_config import celery_app,Task
from celery.schedules import crontab
from datetime import timedelta
from app import app 


class FlaskTask(Task):
    def __call__(self, *args, **kwargs):
        with app.app_context():
            return self.run(*args, **kwargs)
        

celery_app.Task = FlaskTask


celery_app.conf.beat_schedule = {
    'send_daily_reminders': {
        'task': 'send_remainder_email',
        'schedule': crontab(hour=9, minute=0),  # Every day at 9:00 AM
        # 'schedule': timedelta(seconds=30),  # Demo: run every 30 seconds
    },
    'send_monthly_reports': {
        'task': 'send_monthly_report_email',
        'schedule': crontab(day_of_month=1, hour=10, minute=0),  # 1st day of every month at 10:00 AM
        # 'schedule': timedelta(seconds=30),  # Demo: run every 30 seconds
    },
}