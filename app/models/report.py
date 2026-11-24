from datetime import datetime
from app import db

class ReportRecord(db.Model):
    __tablename__ = 'report_records'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    report_type = db.Column(db.String(50), default='comprehensive') # daily, weekly, monthly, annual, premium, product
    format = db.Column(db.String(20), default='pdf')               # pdf, xlsx, csv
    file_path = db.Column(db.String(255), nullable=False)
    date_from = db.Column(db.Date, nullable=True)
    date_to = db.Column(db.Date, nullable=True)
    total_sales_included = db.Column(db.Integer, default=0)
    total_revenue_included = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
