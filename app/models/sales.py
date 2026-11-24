from datetime import datetime, date
from app import db

class Sale(db.Model):
    __tablename__ = 'sales'

    id = db.Column(db.Integer, primary_key=True)
    transaction_id = db.Column(db.String(80), nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    order_date = db.Column(db.Date, nullable=False, default=date.today, index=True)
    
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=True)
    product_name = db.Column(db.String(150), nullable=False)
    
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    category_name = db.Column(db.String(80), default='General')
    
    platform_id = db.Column(db.Integer, db.ForeignKey('platforms.id'), nullable=True)
    platform_name = db.Column(db.String(80), default='Direct')
    
    customer_id = db.Column(db.Integer, db.ForeignKey('customers.id'), nullable=True)
    customer_name = db.Column(db.String(120), default='Guest Customer')
    region = db.Column(db.String(80), default='North America')
    
    # Financial metrics
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False, default=0.0)
    unit_cost = db.Column(db.Float, nullable=False, default=0.0)
    discount_amount = db.Column(db.Float, default=0.0)
    shipping_fee = db.Column(db.Float, default=0.0)
    tax_amount = db.Column(db.Float, default=0.0)
    
    gross_revenue = db.Column(db.Float, nullable=False, default=0.0)
    net_revenue = db.Column(db.Float, nullable=False, default=0.0)
    total_cost = db.Column(db.Float, nullable=False, default=0.0)
    profit = db.Column(db.Float, nullable=False, default=0.0)
    profit_margin = db.Column(db.Float, default=0.0)  # in percentage e.g. 25.5%
    
    # High-Value Sales Flag
    is_premium = db.Column(db.Boolean, default=False, index=True)
    
    # Logistics / status
    status = db.Column(db.String(30), default='Completed')  # Completed, Pending, Returned, Cancelled
    notes = db.Column(db.Text, default='')
    is_demo = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def calculate_financials(self, premium_threshold=500.0):
        """Calculate and update financial fields."""
        self.gross_revenue = round(self.quantity * self.unit_price, 2)
        self.net_revenue = round(self.gross_revenue - (self.discount_amount or 0.0) + (self.tax_amount or 0.0) + (self.shipping_fee or 0.0), 2)
        self.total_cost = round((self.quantity * self.unit_cost) + (self.shipping_fee or 0.0), 2)
        self.profit = round(self.net_revenue - self.total_cost, 2)
        if self.net_revenue > 0:
            self.profit_margin = round((self.profit / self.net_revenue) * 100, 2)
        else:
            self.profit_margin = 0.0
        self.is_premium = bool(self.net_revenue >= premium_threshold)

    def to_dict(self):
        return {
            'id': self.id,
            'transaction_id': self.transaction_id,
            'order_date': self.order_date.strftime('%Y-%m-%d') if self.order_date else '',
            'product_name': self.product_name,
            'category_name': self.category_name,
            'platform_name': self.platform_name,
            'customer_name': self.customer_name,
            'quantity': self.quantity,
            'unit_price': self.unit_price,
            'unit_cost': self.unit_cost,
            'gross_revenue': self.gross_revenue,
            'net_revenue': self.net_revenue,
            'total_cost': self.total_cost,
            'profit': self.profit,
            'profit_margin': self.profit_margin,
            'is_premium': self.is_premium,
            'status': self.status,
            'region': self.region,
            'is_demo': self.is_demo
        }

    def __repr__(self):
        return f'<Sale {self.transaction_id}: ${self.net_revenue}>'
