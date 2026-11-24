from flask import Blueprint, render_template, request, jsonify
from flask_login import current_user
from app.models.sales import Sale
from app.models.product import Product
from app.models.platform import Platform
from app.models.category import Category
from app.models.report import ReportRecord

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Futuristic 3D Landing Page."""
    return render_template('landing.html', is_landing=True)

@main_bp.route('/api/health')
def health_check():
    """Platform health and telemetry endpoint."""
    return jsonify({
        'status': 'ONLINE',
        'platform': 'SALES NEXUS',
        'version': '2.4.0-Enterprise',
        'engine': 'Python 3.14 List Comprehension Engine',
        'database': 'SQLite / SQLAlchemy ORM',
        'ai_core': 'Scikit-Learn ML & Local AI Analyst'
    })

@main_bp.route('/api/global-search')
def global_search():
    """Unified search across pages, transactions, products, platforms, and reports."""
    q = request.args.get('q', '').strip()
    if not q or len(q) < 2:
        return jsonify({'results': []})

    user_id = current_user.id if current_user.is_authenticated else None
    results = []

    # 1. Navigation Pages
    pages = [
        {'title': 'Executive Dashboard', 'category': 'Pages', 'url': '/dashboard/', 'icon': 'layout-dashboard'},
        {'title': 'High-Value Premium Sales', 'category': 'Pages', 'url': '/sales/premium', 'icon': 'gem'},
        {'title': 'Sales Explorer', 'category': 'Pages', 'url': '/sales/explorer', 'icon': 'table'},
        {'title': 'Add New Transaction', 'category': 'Pages', 'url': '/sales/add', 'icon': 'plus-circle'},
        {'title': 'Bulk Data Import (CSV/Excel)', 'category': 'Pages', 'url': '/imports/csv', 'icon': 'upload-cloud'},
        {'title': 'AI Sales Analyst', 'category': 'AI & Intelligence', 'url': '/ai/analyst', 'icon': 'bot'},
        {'title': 'ML Sales Forecasting', 'category': 'AI & Intelligence', 'url': '/ai/forecast', 'icon': 'trending-up'},
        {'title': 'Anomaly Detection', 'category': 'AI & Intelligence', 'url': '/ai/anomalies', 'icon': 'alert-triangle'},
        {'title': 'Multi-Channel Platform Comparison', 'category': 'Analytics', 'url': '/analytics/platforms', 'icon': 'share-2'},
        {'title': 'Report Generation Center', 'category': 'Reports', 'url': '/reports/', 'icon': 'file-text'},
        {'title': 'What-If Business Simulator', 'category': 'Business Tools', 'url': '/tools/what-if', 'icon': 'sliders'},
        {'title': 'Business Goal Tracking', 'category': 'Business Tools', 'url': '/tools/goals', 'icon': 'target'},
        {'title': 'Platform Settings & Demo Data', 'category': 'System', 'url': '/settings/', 'icon': 'settings'},
    ]
    for p in pages:
        if q.lower() in p['title'].lower() or q.lower() in p['category'].lower():
            results.append(p)

    if user_id:
        # 2. Matching Transactions
        sales = Sale.query.filter_by(user_id=user_id).filter(
            (Sale.transaction_id.ilike(f'%{q}%')) |
            (Sale.product_name.ilike(f'%{q}%')) |
            (Sale.customer_name.ilike(f'%{q}%'))
        ).limit(5).all()
        for s in sales:
            results.append({
                'title': f"{s.transaction_id}: {s.product_name} (${s.net_revenue:,.2f})",
                'category': 'Sales Transactions',
                'url': f'/sales/explorer?q={s.transaction_id}',
                'icon': 'receipt'
            })

        # 3. Matching Products
        products = Product.query.filter_by(user_id=user_id).filter(Product.name.ilike(f'%{q}%')).limit(4).all()
        for pr in products:
            results.append({
                'title': f"{pr.name} (SKU: {pr.sku or 'N/A'})",
                'category': 'Products',
                'url': f'/products/?q={pr.name}',
                'icon': 'box'
            })

    return jsonify({'results': results})
