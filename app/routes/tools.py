from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from datetime import datetime, date, timedelta
from app import db
from app.models.goal import BusinessGoal
from app.models.sales import Sale

tools_bp = Blueprint('tools', __name__)

@tools_bp.route('/goals', methods=['GET', 'POST'])
@login_required
def goals():
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        metric_type = request.form.get('metric_type', 'revenue')
        target_value = float(request.form.get('target_value', 10000.0))
        period = request.form.get('period', 'Monthly')
        end_date_str = request.form.get('end_date')

        end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date() if end_date_str else (date.today() + timedelta(days=30))

        # Calculate current progress from actual database
        sales = Sale.query.filter_by(user_id=current_user.id).all()
        if metric_type == 'revenue':
            curr = sum([s.net_revenue for s in sales])
        elif metric_type == 'profit':
            curr = sum([s.profit for s in sales])
        elif metric_type == 'orders':
            curr = len(sales)
        elif metric_type == 'premium_count':
            curr = len([s for s in sales if s.is_premium])
        else:
            curr = 0.0

        goal = BusinessGoal(
            user_id=current_user.id,
            title=title or 'Quarterly Revenue Target',
            metric_type=metric_type,
            target_value=target_value,
            current_value=round(curr, 2),
            period=period,
            end_date=end_date,
            status='Achieved' if curr >= target_value else 'In Progress'
        )
        db.session.add(goal)
        db.session.commit()
        flash('New business goal created successfully.', 'success')
        return redirect(url_for('tools.goals'))

    goals_list = BusinessGoal.query.filter_by(user_id=current_user.id).order_by(BusinessGoal.created_at.desc()).all()
    return render_template('tools/goals.html', goals=goals_list)

@tools_bp.route('/what-if')
@login_required
def what_if():
    """Interactive What-If Financial Simulation Sandbox."""
    sales = Sale.query.filter_by(user_id=current_user.id).all()
    
    # Baseline metrics
    base_orders = len(sales) or 100
    base_rev = sum([s.net_revenue for s in sales]) or 50000.0
    base_cost = sum([s.total_cost for s in sales]) or 30000.0
    base_profit = base_rev - base_cost
    base_aov = round(base_rev / base_orders, 2)
    base_margin = round((base_profit / base_rev) * 100, 1) if base_rev > 0 else 0.0

    return render_template(
        'tools/what_if.html',
        base_orders=base_orders,
        base_rev=base_rev,
        base_profit=base_profit,
        base_aov=base_aov,
        base_margin=base_margin
    )
