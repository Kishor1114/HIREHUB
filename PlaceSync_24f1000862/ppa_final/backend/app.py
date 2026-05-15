import os
from flask import Flask
from flask_cors import CORS
from extensions import db, cache, celery
from models.database import create_tables, seed_admin


def create_app():
    app = Flask(__name__)

    app.config['SECRET_KEY'] = 'ppa_secret_key_2025_xK9mL'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///placement_portal.db'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['UPLOAD_FOLDER'] = os.path.join(os.path.dirname(__file__), 'uploads')
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

    # Fix session cookies for cross-origin (Vue :8080 → Flask :5000)
    app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
    app.config['SESSION_COOKIE_HTTPONLY'] = True
    app.config['SESSION_COOKIE_SECURE'] = False

    app.config['CELERY_BROKER_URL'] = 'redis://localhost:6379/0'
    app.config['CELERY_RESULT_BACKEND'] = 'redis://localhost:6379/0'

    app.config['CACHE_TYPE'] = 'RedisCache'
    app.config['CACHE_REDIS_URL'] = 'redis://localhost:6379/1'
    app.config['CACHE_DEFAULT_TIMEOUT'] = 300

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    cache.init_app(app)

    celery.conf.update(
        broker_url=app.config['CELERY_BROKER_URL'],
        result_backend=app.config['CELERY_RESULT_BACKEND'],
        timezone='Asia/Kolkata',
        beat_schedule={
            'daily-reminders': {
                'task': 'tasks.send_daily_reminders',
                'schedule': 86400,
            },
            'monthly-report': {
                'task': 'tasks.send_monthly_report',
                'schedule': 2592000,
            },
        }
    )

    class ContextTask(celery.Task):
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask

    CORS(app, supports_credentials=True,
         origins=['http://localhost:8080', 'http://127.0.0.1:8080',
                  'http://localhost:5173', 'http://127.0.0.1:5173'])

    from routes.auth    import auth_bp
    from routes.admin   import admin_bp
    from routes.company import company_bp
    from routes.student import student_bp
    from routes.drives  import drives_bp

    app.register_blueprint(auth_bp,    url_prefix='/api/auth')
    app.register_blueprint(admin_bp,   url_prefix='/api/admin')
    app.register_blueprint(company_bp, url_prefix='/api/company')
    app.register_blueprint(student_bp, url_prefix='/api/student')
    app.register_blueprint(drives_bp,  url_prefix='/api/drives')

    with app.app_context():
        create_tables()
        seed_admin()

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
