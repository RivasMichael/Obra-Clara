from pathlib import Path

from dotenv import load_dotenv
from flask import Flask, render_template

load_dotenv()

from app.config import Config
from app.extensions import db, migrate


def create_app(config_object=Config):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_object)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)

    from app.models import Obra
    from app.main import bp as main_bp
    from app.obras import bp as obras_bp
    from app.analysis import bp as analysis_bp
    from bot.webhook import bp as telegram_bp, configure_telegram_webhook
    app.register_blueprint(main_bp)
    app.register_blueprint(obras_bp)
    app.register_blueprint(analysis_bp)
    app.register_blueprint(telegram_bp)
    configure_telegram_webhook(app)

    from app.utils import formato_fecha, formato_moneda, mostrar
    app.jinja_env.filters.update(moneda=formato_moneda, fecha=formato_fecha, mostrar=mostrar)

    @app.errorhandler(404)
    def not_found(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(error):
        db.session.rollback()
        return render_template("errors/500.html"), 500

    @app.cli.command("seed-demo")
    def seed_demo():
        from app.seed import load_demo_data
        count = load_demo_data()
        print(f"Datos demostrativos cargados: {count}")

    return app
