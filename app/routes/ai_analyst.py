from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app.services.ai_agent import AISalesAnalyst
from app.ml.forecasting import forecast_sales_revenue
from app.ml.anomaly_detection import detect_sales_anomalies
from app.ml.insights import generate_business_insights

ai_bp = Blueprint('ai', __name__)

@ai_bp.route('/analyst')
@login_required
def analyst():
    return render_template('ai/analyst.html')

@ai_bp.route('/api/chat', methods=['POST'])
@login_required
def api_chat():
    data = request.get_json() or {}
    message = data.get('message', '').strip()
    if not message:
        return jsonify({'error': 'Message cannot be empty.'}), 400

    response = AISalesAnalyst.answer_query(user_id=current_user.id, user_query=message)
    return jsonify(response)

@ai_bp.route('/insights')
@login_required
def insights():
    insights_list = generate_business_insights(user_id=current_user.id)
    return render_template('ai/insights.html', insights=insights_list)

@ai_bp.route('/forecast')
@login_required
def forecast():
    days = request.args.get('days', 14, type=int)
    forecast_data = forecast_sales_revenue(user_id=current_user.id, forecast_days=days)
    return render_template('ai/forecast.html', forecast=forecast_data, days=days)

@ai_bp.route('/anomalies')
@login_required
def anomalies():
    anomalies_list = detect_sales_anomalies(user_id=current_user.id)
    return render_template('ai/anomalies.html', anomalies=anomalies_list)
