from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from datetime import date, timedelta
from app.services.calculations import compute_kpis, get_chart_data
from app.services.aggregation import aggregate_sales_metrics
from app.models.sales import Sale
from app.models.platform import Platform
from app.models.goal import BusinessGoal
from app.models.notification import Notification

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    period = request.args.get('period', '30d')
    platform = request.args.get('platform', 'All')

    today = date.today()
    if period == '7d':
        start_date = today - timedelta(days=7)
    elif period == '30d':
        start_date = today - timedelta(days=30)
    elif period == '90d':
        start_date = today - timedelta(days=90)
    else:
        start_date = None

    kpis = compute_kpis(user_id=current_user.id, start_date=start_date, end_date=today, platform=platform)
    chart_payload = get_chart_data(user_id=current_user.id, days=30 if period == '30d' else (7 if period == '7d' else 90))

    # Recent transactions
    recent_sales = Sale.query.filter_by(user_id=current_user.id).order_by(Sale.order_date.desc()).limit(8).all()
    
    # Active platforms for dropdown
    platforms = Platform.query.filter_by(user_id=current_user.id).all()

    # Active business goals
    active_goals = BusinessGoal.query.filter_by(user_id=current_user.id).limit(3).all()

    # Unread notifications
    unread_notifs = Notification.query.filter_by(user_id=current_user.id, is_read=False).order_by(Notification.created_at.desc()).limit(5).all()

    return render_template(
        'dashboard/index.html',
        kpis=kpis,
        charts=chart_payload,
        recent_sales=recent_sales,
        platforms=platforms,
        goals=active_goals,
        notifications=unread_notifs,
        selected_period=period,
        selected_platform=platform
    )

@dashboard_bp.route('/api/kpis')
@login_required
def api_kpis():
    period = request.args.get('period', '30d')
    platform = request.args.get('platform', 'All')
    today = date.today()
    start_date = today - timedelta(days=int(period.replace('d', ''))) if 'd' in period else None
    data = compute_kpis(user_id=current_user.id, start_date=start_date, end_date=today, platform=platform)
    return jsonify(data)

@dashboard_bp.route('/api/charts')
@login_required
def api_charts():
    days = int(request.args.get('days', 30))
    data = get_chart_data(user_id=current_user.id, days=days)
    return jsonify(data)
