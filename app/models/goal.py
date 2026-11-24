from datetime import datetime, date
from app import db

class BusinessGoal(db.Model):
    __tablename__ = 'business_goals'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    title = db.Column(db.String(150), nullable=False)
    metric_type = db.Column(db.String(50), default='revenue')  # revenue, profit, orders, units, premium_count
    target_value = db.Column(db.Float, nullable=False)
    current_value = db.Column(db.Float, default=0.0)
    period = db.Column(db.String(30), default='Monthly')      # Monthly, Quarterly, Annual, Weekly
    start_date = db.Column(db.Date, default=date.today)
    end_date = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(30), default='In Progress')  # In Progress, Achieved, Expired
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def percentage_complete(self):
        if self.target_value and self.target_value > 0:
            pct = (self.current_value / self.target_value) * 100
            return min(round(pct, 1), 100.0)
        return 0.0

    @property
    def remaining_amount(self):
        return max(0.0, round(self.target_value - self.current_value, 2))
