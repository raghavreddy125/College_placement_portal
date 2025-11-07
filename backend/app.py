from flask import Flask, jsonify
from .config import Config
from .extensions import db, migrate, login_manager, mail, cors
from backend.auth import auth_bp
from backend.placement import placement_bp  # ✅ this line is critical
from . import models

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    mail.init_app(app)
    cors.init_app(app)

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(placement_bp, url_prefix='/placement')  # ✅ this line too

    @app.route('/')
    def home():
        return jsonify({"message": "Placement Portal Backend Running ✅"})

    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
