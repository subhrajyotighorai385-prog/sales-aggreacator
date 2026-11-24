"""
SALES NEXUS - Automated Business Insights Feed
Generates data-driven executive insights using real database aggregations.
"""

from typing import List, Dict, Any
from app.models.sales import Sale

def generate_business_insights(user_id: int) -> List[Dict[str, Any]]:
    """
    Analyzes user sales data to produce structured, actionable business insights.
    """
    sales = Sale.query.filter_by(user_id=user_id).all()
    insights = []

    if not sales:
        return [{
            'title': 'Awaiting Transaction Data',
            'category': 'System',
            'severity': 'info',
            'description': 'No transaction records found. Add transactions or import a dataset to activate AI Business Intelligence.',
            'metric': '0 Records',
            'action': 'Add First Sale'
        }]

    total_revenue = sum([s.net_revenue for s in sales])
    total_profit = sum([s.profit for s in sales])
    overall_margin = round((total_profit / total_revenue) * 100, 1) if total_revenue > 0 else 0.0

    # 1. Premium Sales Dominance (Academic list-comprehension based)
    premium_sales = [s for s in sales if s.is_premium]
    premium_revenue = sum([s.net_revenue for s in premium_sales])
    premium_pct = round((premium_revenue / total_revenue) * 100, 1) if total_revenue > 0 else 0.0

    if premium_pct >= 40.0:
        insights.append({
            'title': 'High-Value Transactions Driving Growth',
            'category': 'Revenue Strategy',
            'severity': 'success',
            'description': f'Premium transactions account for {premium_pct}% of total gross revenue while comprising only {round((len(premium_sales)/len(sales))*100, 1)}% of order volume.',
            'metric': f'${premium_revenue:,.2f} ({premium_pct}%)',
            'action': 'Expand Premium Tier Offerings'
        })
    else:
        insights.append({
            'title': 'High-Value Sales Upsell Potential',
            'category': 'Growth',
            'severity': 'warning',
            'description': f'Only {premium_pct}% of your revenue comes from high-value sales. Bundling products could elevate average transaction size.',
            'metric': f'{premium_pct}% High-Value Share',
            'action': 'Introduce Product Bundles'
        })

    # 2. Platform Performance Contribution
    platform_map = {}
    for s in sales:
        platform_map[s.platform_name] = platform_map.get(s.platform_name, 0.0) + s.net_revenue

    if platform_map:
        top_platform = max(platform_map.items(), key=lambda x: x[1])
        top_plat_pct = round((top_platform[1] / total_revenue) * 100, 1) if total_revenue > 0 else 0.0
        insights.append({
            'title': f'{top_platform[0]} is Dominant Sales Channel',
            'category': 'Channel Analytics',
            'severity': 'info',
            'description': f'{top_platform[0]} generated ${top_platform[1]:,.2f}, representing {top_plat_pct}% of all recorded channel turnover.',
            'metric': f'{top_plat_pct}% Platform Share',
            'action': 'Optimize Ad Spend on Top Channel'
        })

    # 3. Profit Margin Health
    if overall_margin >= 30.0:
        insights.append({
            'title': 'Robust Profit Margins Sustained',
            'category': 'Profitability',
            'severity': 'success',
            'description': f'Your aggregate net profit margin stands strong at {overall_margin}%, outperforming standard e-commerce retail benchmarks.',
            'metric': f'{overall_margin}% Margin',
            'action': 'Reinvest in Customer Acquisition'
        })
    elif overall_margin < 15.0:
        insights.append({
            'title': 'Profit Margin Compression Alert',
            'category': 'Financial Health',
            'severity': 'danger',
            'description': f'Current net margin has contracted to {overall_margin}%. Rising fulfillment costs or steep discounting are cutting into margins.',
            'metric': f'{overall_margin}% Margin',
            'action': 'Audit Unit Costs & Discounts'
        })

    # 4. Top Performing Product
    product_map = {}
    for s in sales:
        product_map[s.product_name] = product_map.get(s.product_name, 0.0) + s.net_revenue

    if product_map:
        top_product = max(product_map.items(), key=lambda x: x[1])
        insights.append({
            'title': f'Flagship Product: {top_product[0]}',
            'category': 'Product Leadership',
            'severity': 'info',
            'description': f'Leading individual revenue generator with ${top_product[1]:,.2f} in total sales volume.',
            'metric': f'${top_product[1]:,.2f} Revenue',
            'action': 'Ensure Continuous Inventory Supply'
        })

    return insights
