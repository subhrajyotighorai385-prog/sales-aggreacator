from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from app import db

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    full_name = db.Column(db.String(100), default='Executive User')
    business_name = db.Column(db.String(150), default='Nexus Global Enterprises')
    role = db.Column(db.String(30), default='Administrator')
    currency = db.Column(db.String(10), default='USD')
    premium_threshold = db.Column(db.Float, default=500.0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Settings preferences
    dark_mode = db.Column(db.Boolean, default=True)
    date_format = db.Column(db.String(20), default='%Y-%m-%d')
    auto_anomaly_alert = db.Column(db.Boolean, default=True)

    # Relationships
    sales = db.relationship('Sale', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    products = db.relationship('Product', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    categories = db.relationship('Category', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    platforms = db.relationship('Platform', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    customers = db.relationship('Customer', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='recipient', lazy='dynamic', cascade='all, delete-orphan')
    goals = db.relationship('BusinessGoal', backref='owner', lazy='dynamic', cascade='all, delete-orphan')
    import_batches = db.relationship('ImportBatch', backref='user', lazy='dynamic', cascade='all, delete-orphan')
    reports = db.relationship('ReportRecord', backref='owner', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'
