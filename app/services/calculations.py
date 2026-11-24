"""
SALES NEXUS - Financial Calculations & Metrics Engine
Provides precision financial calculations, KPIs, MoM growth rates, and margins.
"""

from datetime import datetime, timedelta, date
from typing import List, Dict, Any, Optional
from sqlalchemy import func
from app import db
from app.models.sales import Sale

def compute_kpis(user_id: int, start_date: Optional[date] = None, end_date: Optional[date] = None, platform: Optional[str] = None) -> Dict[str, Any]:
    """
    Computes key performance indicators with previous period comparison for growth rates.
    """
    query = Sale.query.filter_by(user_id=user_id)
    
    if start_date:
        query = query.filter(Sale.order_date >= start_date)
    if end_date:
        query = query.filter(Sale.order_date <= end_date)
    if platform and platform != 'All':
        query = query.filter(Sale.platform_name == platform)

    current_sales = query.all()

    # Calculate current metrics using list comprehensions
    total_orders = len(current_sales)
    total_revenue = round(sum([s.net_revenue for s in current_sales]), 2)
    total_cost = round(sum([s.total_cost for s in current_sales]), 2)
    net_profit = round(sum([s.profit for s in current_sales]), 2)
    units_sold = sum([s.quantity for s in current_sales])
    
    avg_order_value = round(total_revenue / total_orders, 2) if total_orders else 0.0
    profit_margin = round((net_profit / total_revenue) * 100, 2) if total_revenue > 0 else 0.0
    
    # Premium sales count & revenue (using list comprehension)
    premium_sales = [s for s in current_sales if s.is_premium]
    premium_count = len(premium_sales)
    premium_revenue = round(sum([s.net_revenue for s in premium_sales]), 2)
    premium_pct = round((premium_revenue / total_revenue) * 100, 1) if total_revenue > 0 else 0.0

    # Calculate Previous Period for Growth Rate
    if start_date and end_date:
        duration = (end_date - start_date).days or 30
        prev_start = start_date - timedelta(days=duration)
        prev_end = start_date - timedelta(days=1)
    else:
        # Default previous 30 days vs preceding 30 days
        prev_start = date.today() - timedelta(days=60)
        prev_end = date.today() - timedelta(days=31)

    prev_query = Sale.query.filter_by(user_id=user_id).filter(Sale.order_date >= prev_start, Sale.order_date <= prev_end)
    if platform and platform != 'All':
        prev_query = prev_query.filter(Sale.platform_name == platform)
    
    prev_sales = prev_query.all()
    prev_revenue = sum([s.net_revenue for s in prev_sales])
    prev_profit = sum([s.profit for s in prev_sales])
    prev_orders = len(prev_sales)

    # Growth calculations
    rev_growth = round(((total_revenue - prev_revenue) / prev_revenue) * 100, 1) if prev_revenue > 0 else (100.0 if total_revenue > 0 else 0.0)
    profit_growth = round(((net_profit - prev_profit) / prev_profit) * 100, 1) if prev_profit > 0 else (100.0 if net_profit > 0 else 0.0)
    order_growth = round(((total_orders - prev_orders) / prev_orders) * 100, 1) if prev_orders > 0 else (100.0 if total_orders > 0 else 0.0)

    return {
        'total_revenue': total_revenue,
        'net_profit': net_profit,
        'total_orders': total_orders,
        'units_sold': units_sold,
        'avg_order_value': avg_order_value,
        'profit_margin': profit_margin,
        'premium_count': premium_count,
        'premium_revenue': premium_revenue,
        'premium_percentage': premium_pct,
        'revenue_growth': rev_growth,
        'profit_growth': profit_growth,
        'order_growth': order_growth,
        'prev_revenue': round(prev_revenue, 2),
        'prev_profit': round(prev_profit, 2)
    }

def get_chart_data(user_id: int, days: int = 30) -> Dict[str, Any]:
    """
    Assembles structured data formatted for Chart.js rendering.
    """
    cutoff = date.today() - timedelta(days=days)
    sales = Sale.query.filter_by(user_id=user_id).filter(Sale.order_date >= cutoff).order_date_asc = (
        Sale.query.filter_by(user_id=user_id).filter(Sale.order_date >= cutoff).order_by(Sale.order_date.asc()).all()
    )

    # 1. Daily Revenue and Profit
    daily_map = {}
    for s in sales:
        d_str = s.order_date.strftime('%Y-%m-%d')
        if d_str not in daily_map:
            daily_map[d_str] = {'revenue': 0.0, 'profit': 0.0, 'orders': 0}
        daily_map[d_str]['revenue'] += s.net_revenue
        daily_map[d_str]['profit'] += s.profit
        daily_map[d_str]['orders'] += 1

    sorted_dates = sorted(daily_map.keys())
    chart_dates = sorted_dates[-days:] if len(sorted_dates) > days else sorted_dates
    chart_rev = [round(daily_map[d]['revenue'], 2) for d in chart_dates]
    chart_prof = [round(daily_map[d]['profit'], 2) for d in chart_dates]

    # 2. Sales by Platform (List comprehension & grouping)
    all_platforms = list(set([s.platform_name for s in sales]))
    platform_rev = {p: sum([s.net_revenue for s in sales if s.platform_name == p]) for p in all_platforms}
    
    # 3. Category Distribution
    all_categories = list(set([s.category_name for s in sales]))
    category_rev = {c: sum([s.net_revenue for s in sales if s.category_name == c]) for c in all_categories}

    # 4. Premium vs Standard Split
    premium_total = sum([s.net_revenue for s in sales if s.is_premium])
    standard_total = sum([s.net_revenue for s in sales if not s.is_premium])

    return {
        'timeline': {
            'labels': chart_dates,
            'revenue': chart_rev,
            'profit': chart_prof
        },
        'platforms': {
            'labels': list(platform_rev.keys()),
            'data': [round(v, 2) for v in platform_rev.values()]
        },
        'categories': {
            'labels': list(category_rev.keys()),
            'data': [round(v, 2) for v in category_rev.values()]
        },
        'premium_split': {
            'labels': ['High-Value Premium Sales', 'Standard Sales'],
            'data': [round(premium_total, 2), round(standard_total, 2)]
        }
    }
