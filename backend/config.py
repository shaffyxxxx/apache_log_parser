import os
from datetime import timedelta

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-prod'
    DEBUG = os.environ.get('DEBUG', 'False').lower() == 'true'
    HOST = os.environ.get('HOST', '127.0.0.1')  
    PORT = int(os.environ.get('PORT', 5000))
    
    DB_USER = os.environ.get('DB_USER', 'log_user')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'your_password')
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = os.environ.get('DB_PORT', '3306')
    DB_NAME = os.environ.get('DB_NAME', 'apache_logs_db')
    
    SQLALCHEMY_DATABASE_URI = (
        f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    LOG_DIRECTORY = os.environ.get('LOG_DIRECTORY', 'logs')
    LOG_FILE_MASK = os.environ.get('LOG_FILE_MASK', 'access.log*')
    
    CRON_ENABLED = os.environ.get('CRON_ENABLED', 'True').lower() == 'true'
    CRON_INTERVAL_MINUTES = int(os.environ.get('CRON_INTERVAL', 15))
 
    PERMANENT_SESSION_LIFETIME = timedelta(hours=24)