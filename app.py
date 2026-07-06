from flask import Flask, render_template
from flask_login import current_user

from config import Config
from extensions import db, login_manager, csrf
from models import User


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from routes.auth import auth_bp
    from routes.main import main_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.context_processor
    def inject_globals():
        from datetime import datetime, timezone
        return {"now": datetime.now(timezone.utc)}

    @app.errorhandler(403)
    def forbidden(e):
        return render_template("errors/404.html", code=403,
                                message="You don't have permission to view this page."), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html", code=404,
                                message="That page doesn't exist."), 404

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
