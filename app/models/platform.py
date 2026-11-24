from datetime import datetime
from app import db

class Platform(db.Model):
    __tablename__ = 'platforms'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    slug = db.Column(db.String(100), nullable=False)
    icon = db.Column(db.String(50), default='shopping-cart')
    color = db.Column(db.String(20), default='#3b82f6')
    is_active = db.Column(db.Boolean, default=True)
    commission_rate = db.Column(db.Float, default=0.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    sales = db.relationship('Sale', backref='platform_rel', lazy='dynamic')

    def __repr__(self):
        return f'<Platform {self.name}>'
