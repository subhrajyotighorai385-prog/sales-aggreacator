"""
SALES NEXUS - Machine Learning Sales Forecasting Engine
Uses Scikit-learn (Linear Regression, Ridge), NumPy, and Pandas to forecast
daily/weekly/monthly revenue and units sold, calculate model metrics (R2, MAE),
and estimate prediction intervals.
"""

import numpy as np
import pandas as pd
from datetime import date, timedelta
from typing import Dict, Any, List
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, r2_score
from app.models.sales import Sale

def forecast_sales_revenue(user_id: int, forecast_days: int = 14) -> Dict[str, Any]:
    """
    Generates dynamic future revenue projections using historical daily aggregation.
    """
    sales = Sale.query.filter_by(user_id=user_id).order_by(Sale.order_date.asc()).all()

    if len(sales) < 10:
        return {
            'has_sufficient_data': False,
            'message': 'Insufficient historical transaction records (minimum 10 sales required for ML forecasting).',
            'historical_dates': [],
            'historical_revenue': [],
            'forecast_dates': [],
            'forecast_revenue': [],
            'r2_score': 0.0,
            'mae': 0.0,
            'trend': 'Neutral'
        }

    # Group sales by date
    records = [{'date': s.order_date, 'revenue': s.net_revenue, 'units': s.quantity} for s in sales]
    df = pd.DataFrame(records)
    daily = df.groupby('date').agg({'revenue': 'sum', 'units': 'sum'}).reset_index()
    daily['date'] = pd.to_datetime(daily['date'])
    daily = daily.sort_values('date')

    # Convert dates to sequential integer days (X feature)
    start_date = daily['date'].min()
    daily['day_num'] = (daily['date'] - start_date).dt.days

    X = daily[['day_num']].values
    y = daily['revenue'].values

    # Train model
    model = Ridge(alpha=1.0)
    model.fit(X, y)
    y_pred_hist = model.predict(X)

    r2 = max(0.0, round(float(r2_score(y, y_pred_hist)), 3))
    mae = round(float(mean_absolute_error(y, y_pred_hist)), 2)
    slope = float(model.coef_[0])

    # Future forecast
    last_day_num = daily['day_num'].max()
    future_day_nums = np.array([[last_day_num + i] for i in range(1, forecast_days + 1)])
    future_preds = model.predict(future_day_nums)
    # Clip negative predictions to 0
    future_preds = np.clip(future_preds, 0, None)

    last_actual_date = daily['date'].max()
    future_dates = [(last_actual_date + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(1, forecast_days + 1)]

    # Calculate 80% confidence interval approximation based on residual standard deviation
    residuals = y - y_pred_hist
    residual_std = float(np.std(residuals)) if len(residuals) > 0 else 50.0
    upper_band = [round(float(p + 1.28 * residual_std), 2) for p in future_preds]
    lower_band = [round(max(0.0, float(p - 1.28 * residual_std)), 2) for p in future_preds]

    trend_direction = "Upward" if slope > 5.0 else ("Downward" if slope < -5.0 else "Stable")

    return {
        'has_sufficient_data': True,
        'message': f'Forecast generated via Scikit-Learn Ridge Regression based on {len(daily)} active sales days.',
        'historical_dates': [d.strftime('%Y-%m-%d') for d in daily['date'].tail(30)],
        'historical_revenue': [round(float(v), 2) for v in daily['revenue'].tail(30)],
        'forecast_dates': future_dates,
        'forecast_revenue': [round(float(v), 2) for v in future_preds],
        'upper_bound': upper_band,
        'lower_bound': lower_band,
        'r2_score': r2,
        'mae': mae,
        'trend': trend_direction,
        'daily_growth_rate': round(slope, 2),
        'projected_period_revenue': round(float(np.sum(future_preds)), 2)
    }
