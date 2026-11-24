from flask import Blueprint, render_template, request
from flask_login import login_required, current_user
from datetime import date, timedelta
from app.models.sales import Sale
from app.models.platform import Platform
from app.models.customer import Customer

analytics_bp = Blueprint('analytics', __name__)

@analytics_bp.route('/revenue')
@login_required
def revenue():
    sales = Sale.query.filter_by(user_id=current_user.id).order_by(Sale.order_date.asc()).all()
    total_rev = sum([s.net_revenue for s in sales])
    gross_rev = sum([s.gross_revenue for s in sales])
    total_discounts = sum([s.discount_amount for s in sales])
    total_shipping = sum([s.shipping_fee for s in sales])

    # Monthly breakdown
    monthly = {}
    for s in sales:
        m_str = s.order_date.strftime('%Y-%m')
        monthly[m_str] = monthly.get(m_str, 0.0) + s.net_revenue
    
    sorted_months = sorted(monthly.items())

    return render_template(
        'analytics/revenue.html',
        total_rev=total_rev,
        gross_rev=gross_rev,
        total_discounts=total_discounts,
        total_shipping=total_shipping,
        months=sorted_months
    )

@analytics_bp.route('/profit')
@login_required
def profit():
    sales = Sale.query.filter_by(user_id=current_user.id).all()
    total_rev = sum([s.net_revenue for s in sales])
    total_cost = sum([s.total_cost for s in sales])
    total_profit = sum([s.profit for s in sales])
    margin = round((total_profit / total_rev) * 100, 2) if total_rev > 0 else 0.0

    return render_template(
        'analytics/profit.html',
        total_rev=total_rev,
        total_cost=total_cost,
        total_profit=total_profit,
        margin=margin
    )

@analytics_bp.route('/platforms')
@login_required
def platforms():
    sales = Sale.query.filter_by(user_id=current_user.id).all()
    total_rev = sum([s.net_revenue for s in sales]) or 1.0

    # Group by platform
    plat_stats = {}
    for s in sales:
        p = s.platform_name
        if p not in plat_stats:
            plat_stats[p] = {'revenue': 0.0, 'profit': 0.0, 'orders': 0, 'units': 0}
        plat_stats[p]['revenue'] += s.net_revenue
        plat_stats[p]['profit'] += s.profit
        plat_stats[p]['orders'] += 1
        plat_stats[p]['units'] += s.quantity

    comparison = []
    for p, stats in plat_stats.items():
        rev = stats['revenue']
        prof = stats['profit']
        margin = round((prof / rev) * 100, 1) if rev > 0 else 0.0
        share = round((rev / total_rev) * 100, 1)
        comparison.append({
            'name': p,
            'revenue': round(rev, 2),
            'profit': round(prof, 2),
            'orders': stats['orders'],
            'units': stats['units'],
            'margin': margin,
            'share': share
        })

    comparison.sort(key=lambda x: x['revenue'], reverse=True)

    return render_template('analytics/platforms.html', platforms=comparison)

@analytics_bp.route('/customers')
@login_required
def customers():
    customers = Customer.query.filter_by(user_id=current_user.id).all()
    sales = Sale.query.filter_by(user_id=current_user.id).all()

    # Calculate actual customer totals
    cust_data = []
    for c in customers:
        c_sales = [s for s in sales if s.customer_name == c.name]
        spent = sum([s.net_revenue for s in c_sales])
        orders = len(c_sales)
        cust_data.append({
            'code': c.customer_code,
            'name': c.name,
            'email': c.email,
            'region': c.region,
            'segment': c.segment,
            'orders': orders,
            'spent': round(spent, 2),
            'aov': round(spent / orders, 2) if orders else 0.0
        })

    cust_data.sort(key=lambda x: x['spent'], reverse=True)
    return render_template('analytics/customers.html', customers=cust_data)
