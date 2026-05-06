from flask import Flask
from datetime import datetime
from extensions import db, login_manager
from config import Config
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    @app.context_processor
    def inject_now():
        return {'now': datetime.utcnow()}
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'

    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.admin import admin_bp
    from routes.resume import resume_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(main_bp, url_prefix='/')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(resume_bp, url_prefix='/resume')

    with app.app_context():
        db.create_all()
        from models import User
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            from werkzeug.security import generate_password_hash
            admin_user = User(
                username='admin',
                email='admin@smarthire.com',
                password=generate_password_hash('admin123'),
                is_admin=True,
                full_name='System Administrator'
            )
            db.session.add(admin_user)
            db.session.commit()

    return app

app = create_app()

if __name__ == '__main__':
    app.run(debug=True)
