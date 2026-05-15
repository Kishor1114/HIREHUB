from flask_sqlalchemy import SQLAlchemy
from flask_caching import Cache
from celery import Celery

db = SQLAlchemy()
cache = Cache()
celery = Celery(
    'tasks',
    broker='redis://localhost:6379/0',
    result_backend='redis://localhost:6379/0',
    include=['tasks']
)