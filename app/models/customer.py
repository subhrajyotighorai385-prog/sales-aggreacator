from datetime import datetime
from app import db

class Customer(db.Model):
    __tablename__ = 'customers'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    customer_code = db.Column(db.String(60), index=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), default='')
    region = db.Column(db.String(80), default='Global')
    segment = db.Column(db.String(50), default='Standard')  # Enterprise, Premium, Standard, New
    total_spent = db.Column(db.Float, default=0.0)
    total_orders = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sales = db.relationship('Sale', backref='customer_rel', lazy='dynamic')

    def __repr__(self):
        return f'<Customer {self.name}>'
