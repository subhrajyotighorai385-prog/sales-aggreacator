from datetime import datetime
from app import db

class Category(db.Model):
    __tablename__ = 'categories'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    name = db.Column(db.String(80), nullable=False)
    slug = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255), default='')
    color_code = db.Column(db.String(20), default='#06b6d4')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    products = db.relationship('Product', backref='category_rel', lazy='dynamic')
    sales = db.relationship('Sale', backref='category_rel', lazy='dynamic')

    def __repr__(self):
        return f'<Category {self.name}>'
