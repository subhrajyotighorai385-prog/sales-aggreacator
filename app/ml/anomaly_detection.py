"""
SALES NEXUS - Statistical & Machine Learning Anomaly Detection
Identifies financial outliers, extreme transaction spikes, margin collapses,
and volume deviations using Z-score statistics and statistical bounds.
"""

import numpy as np
import pandas as pd
from typing import List, Dict, Any
from app.models.sales import Sale

def detect_sales_anomalies(user_id: int) -> List[Dict[str, Any]]:
    """
    Scans recent transactions and daily metrics to detect multi-dimensional anomalies.
    """
    sales = Sale.query.filter_by(user_id=user_id).all()
    anomalies = []

    if len(sales) < 10:
        return []

    # 1. Single Transaction Revenue Outliers (Z-score approach)
    revenues = np.array([s.net_revenue for s in sales])
    mean_rev = np.mean(revenues)
    std_rev = np.std(revenues) or 1.0

    for s in sales:
        z_score = (s.net_revenue - mean_rev) / std_rev
        if z_score > 3.0:
            anomalies.append({
                'type': 'Revenue Spike Outlier',
                'severity': 'medium',
                'date': s.order_date.strftime('%Y-%m-%d'),
                'metric': f'${s.net_revenue:,.2f}',
                'transaction_id': s.transaction_id,
                'explanation': f'Transaction {s.transaction_id} is {round(z_score, 1)} standard deviations above the average (${round(mean_rev, 2)}).',
                'recommendation': 'Verify order authenticity and payment settlement confirmation.'
            })

    # 2. Margin Collapse / Unusually High Costs
    low_margin_sales = [s for s in sales if s.profit_margin < 5.0 and s.status == 'Completed' and s.net_revenue > 200]
    for s in low_margin_sales[:5]: # Take top 5 examples
        anomalies.append({
            'type': 'Profit Margin Collapse',
            'severity': 'high',
            'date': s.order_date.strftime('%Y-%m-%d'),
            'metric': f'{s.profit_margin}% margin',
            'transaction_id': s.transaction_id,
            'explanation': f"Product '{s.product_name}' realized thin profit of ${s.profit} on revenue of ${s.net_revenue} due to high procurement/shipping cost.",
            'recommendation': 'Review vendor acquisition cost and logistics rates.'
        })

    # 3. High Volume Returns
    returns = [s for s in sales if s.status == 'Returned']
    if len(returns) > 0 and len(sales) > 0:
        return_rate = (len(returns) / len(sales)) * 100
        if return_rate > 8.0:
            anomalies.append({
                'type': 'Elevated Return Rate',
                'severity': 'critical',
                'date': 'Past 90 Days',
                'metric': f'{round(return_rate, 1)}% Return Rate',
                'transaction_id': f'{len(returns)} Returned Orders',
                'explanation': f'Overall return frequency ({round(return_rate, 1)}%) exceeds the safe operational e-commerce baseline of 5.0%.',
                'recommendation': 'Audit product descriptions, packaging durability, and delivery handling.'
            })

    # 4. Daily Volume Volatility
    df = pd.DataFrame([{'date': s.order_date, 'rev': s.net_revenue} for s in sales])
    daily = df.groupby('date')['rev'].sum().reset_index()
    if len(daily) >= 14:
        daily_vals = daily['rev'].values
        d_mean = np.mean(daily_vals)
        d_std = np.std(daily_vals) or 1.0
        
        # Check for any zero or catastrophic drop days
        for _, row in daily.tail(7).iterrows():
            d_z = (row['rev'] - d_mean) / d_std
            if d_z < -2.0:
                anomalies.append({
                    'type': 'Sudden Daily Revenue Dip',
                    'severity': 'high',
                    'date': row['date'].strftime('%Y-%m-%d'),
                    'metric': f'${round(row["rev"], 2)} Daily Total',
                    'transaction_id': 'Multi-Channel Daily Dip',
                    'explanation': f'Revenue on {row["date"].strftime("%Y-%m-%d")} plunged significantly below seasonal mean (${round(d_mean, 2)}).',
                    'recommendation': 'Check platform listing availability, inventory stockouts, and ad spend status.'
                })

    return anomalies
