import os
from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from app.config import Config

db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'info'

def create_app(config_class=Config):
    """Application factory for Sales Nexus."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # User loader callback for Flask-Login
    from app.models.user import User
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register Custom Jinja2 Filters for Financial Formatting
    @app.template_filter('currency')
    def currency_filter(value):
        try:
            val = float(value or 0)
            return f"${val:,.2f}"
        except (ValueError, TypeError):
            return "$0.00"

    @app.template_filter('percent')
    def percent_filter(value):
        try:
            val = float(value or 0)
            return f"{val:+.1f}%" if val != 0 else "0.0%"
        except (ValueError, TypeError):
            return "0.0%"

    @app.template_filter('compact_num')
    def compact_num_filter(value):
        try:
            val = float(value or 0)
            if abs(val) >= 1_000_000:
                return f"${val/1_000_000:.2f}M"
            elif abs(val) >= 1_000:
                return f"${val/1_000:.1f}k"
            return f"${val:,.2f}"
        except (ValueError, TypeError):
            return "$0.00"

    # Register Blueprints
    from app.routes.main import main_bp
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.sales import sales_bp
    from app.routes.products import products_bp
    from app.routes.imports import imports_bp
    from app.routes.analytics import analytics_bp
    from app.routes.ai_analyst import ai_bp
    from app.routes.reports import reports_bp
    from app.routes.tools import tools_bp
    from app.routes.settings import settings_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp, url_prefix='/dashboard')
    app.register_blueprint(sales_bp, url_prefix='/sales')
    app.register_blueprint(products_bp, url_prefix='/products')
    app.register_blueprint(imports_bp, url_prefix='/imports')
    app.register_blueprint(analytics_bp, url_prefix='/analytics')
    app.register_blueprint(ai_bp, url_prefix='/ai')
    app.register_blueprint(reports_bp, url_prefix='/reports')
    app.register_blueprint(tools_bp, url_prefix='/tools')
    app.register_blueprint(settings_bp, url_prefix='/settings')

    # Global error handlers
    @app.errorhandler(404)
    def page_not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_server_error(e):
        return render_template('errors/500.html'), 500

    # Ensure database tables exist within app context
    with app.app_context():
        from app.models import user, category, platform, product, customer, sales, notification, goal, report, import_batch
        db.create_all()

    return app
