from celery import Celery
from config import Config

def create_celery_app():
    celery = Celery('order_system')
    
    celery.conf.update(
        broker_url=Config.CELERY_BROKER_URL,
        result_backend=Config.CELERY_RESULT_BACKEND,
        task_serializer='json',
        accept_content=['json'],
        result_serializer='json',
        timezone='UTC',
        enable_utc=True,
        beat_schedule={
            'check-warehouse-emails': {
                'task': 'tasks.check_warehouse_emails',  
                'schedule': 300.0,  # 5 mins
            },
        }
    )
    
   
    return celery

celery_app = create_celery_app()

 
import tasks  
    
