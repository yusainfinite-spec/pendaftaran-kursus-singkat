from datetime import date, datetime
import os
import secrets
from flask import Flask, render_template

from routes.courses import courses_bp
from routes.registrations import registrations_bp
from routes.search_detail import search_detail_bp
from routes.summary import summary_bp


def format_rupiah(value):
    try:
        amount = int(value)
    except (TypeError, ValueError):
        return "-"
    if amount == 0:
        return "Gratis"
    return f"Rp {amount:,}".replace(",", ".")


def format_tanggal_id(value):
    if isinstance(value, (date, datetime)):
        return value.strftime("%d/%m/%Y")
    if isinstance(value, str) and value:
        try:
            return datetime.strptime(value, "%Y-%m-%d").strftime("%d/%m/%Y")
        except ValueError:
            return value
    return "-"


def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get("FLASK_SECRET_KEY") or secrets.token_hex(32)

    app.jinja_env.filters["rupiah"] = format_rupiah
    app.jinja_env.filters["tanggal_id"] = format_tanggal_id

    app.register_blueprint(courses_bp)
    app.register_blueprint(search_detail_bp)
    app.register_blueprint(registrations_bp)
    app.register_blueprint(summary_bp)

    @app.route("/", methods=["GET"])
    def index():
        return render_template("index.html")

    @app.errorhandler(404)
    def not_found(_err):
        return (
            render_template(
                "errors/404.html",
                message="Halaman yang Anda cari tidak ditemukan.",
            ),
            404,
        )

    @app.errorhandler(500)
    def server_error(_err):
        return render_template("errors/500.html"), 500

    return app


app = create_app()

if __name__ == "__main__":
    debug_mode = os.environ.get("FLASK_DEBUG", "0").lower() in ("1", "true")
    app.run(host="127.0.0.1", port=5000, debug=debug_mode)
