import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # database
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://postgres:admin@localhost/order_management'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # mail configuration
    EMAIL_HOST = 'smtp.gmail.com'
    EMAIL_PORT = 587
    EMAIL_USER = os.environ.get('EMAIL_USER')
    EMAIL_PASSWORD = os.environ.get('EMAIL_PASSWORD')
    WAREHOUSE_EMAIL = os.environ.get('WAREHOUSE_EMAIL')
    
    # IMAP configuration
    IMAP_HOST = 'imap.gmail.com'
    IMAP_PORT = 993
    
    # celery configuration
    CELERY_BROKER_URL = 'redis://localhost:6379/0'
    CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
    
    # LLM configuration 
    OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
    # openai api paid one 
    
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dhaval'