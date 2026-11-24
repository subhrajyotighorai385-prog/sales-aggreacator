"""
SALES NEXUS - Synthetic Demo Data Generator
Creates rich, realistic multi-channel e-commerce sales datasets for testing,
analytics, AI analysis, forecasting, and academic demonstration.
Clearly tags all records as DEMO DATA with full reset capability.
"""

import random
from datetime import date, timedelta
from app import db
from app.models.user import User
from app.models.category import Category
from app.models.platform import Platform
from app.models.product import Product
from app.models.customer import Customer
from app.models.sales import Sale
from app.models.notification import Notification
from app.models.goal import BusinessGoal

CATEGORIES_DEF = [
    {'name': 'Enterprise Hardware', 'slug': 'enterprise-hardware', 'desc': 'Servers, racks, GPUs, and enterprise networking gear', 'color': '#3b82f6'},
    {'name': 'AI Software & SaaS', 'slug': 'ai-software-saas', 'desc': 'Cloud AI subscriptions, API seats, and developer tools', 'color': '#06b6d4'},
    {'name': 'High-End Electronics', 'slug': 'high-end-electronics', 'desc': 'Workstations, OLED displays, audio mastering equipment', 'color': '#8b5cf6'},
    {'name': 'Luxury Chronographs', 'slug': 'luxury-chronographs', 'desc': 'Precision mechanical timepieces and executive accessories', 'color': '#ec4899'},
    {'name': 'Cybersecurity Peripherals', 'slug': 'cybersecurity-peripherals', 'desc': 'Hardware security keys, biometric scanners, encrypted drives', 'color': '#10b981'},
]

PLATFORMS_DEF = [
    {'name': 'Amazon Business', 'slug': 'amazon-business', 'icon': 'shopping-bag', 'color': '#ff9900'},
    {'name': 'Shopify Plus', 'slug': 'shopify-plus', 'icon': 'shopping-cart', 'color': '#96bf48'},
    {'name': 'Flipkart Enterprise', 'slug': 'flipkart-enterprise', 'icon': 'package', 'color': '#2874f0'},
    {'name': 'eBay Commercial', 'slug': 'ebay-commercial', 'icon': 'globe', 'color': '#e53238'},
    {'name': 'Direct Enterprise Portal', 'slug': 'direct-enterprise-portal', 'icon': 'shield-check', 'color': '#06b6d4'},
]

PRODUCTS_DEF = [
    {'name': 'Nexus Neural Accelerator GPU V4', 'category': 'Enterprise Hardware', 'cost': 1200.0, 'price': 2499.0, 'sku': 'NN-ACCEL-V4'},
    {'name': 'QuantumCore Edge Server 32-TB', 'category': 'Enterprise Hardware', 'cost': 2100.0, 'price': 4200.0, 'sku': 'QC-SRV-32TB'},
    {'name': 'Nexus AI Studio Annual Enterprise Seat', 'category': 'AI Software & SaaS', 'cost': 150.0, 'price': 1200.0, 'sku': 'NX-SaaS-ENT'},
    {'name': 'Synthetix LLM Developer Token Tier 3', 'category': 'AI Software & SaaS', 'cost': 80.0, 'price': 650.0, 'sku': 'SYN-LLM-T3'},
    {'name': 'UltraVision 8K Colorist Monitor 34"', 'category': 'High-End Electronics', 'cost': 650.0, 'price': 1350.0, 'sku': 'UV-8K-34M'},
    {'name': 'AeroSpace Sound Master ANC Headset', 'category': 'High-End Electronics', 'cost': 120.0, 'price': 349.0, 'sku': 'AS-ANC-PRO'},
    {'name': 'Nexus Chrono Precision Tourbillon', 'category': 'Luxury Chronographs', 'cost': 850.0, 'price': 2850.0, 'sku': 'NX-CHRONO-TB'},
    {'name': 'Titanium Executive Smart Ring Gen-2', 'category': 'Luxury Chronographs', 'cost': 95.0, 'price': 299.0, 'sku': 'TI-RING-G2'},
    {'name': 'Sentinel BioKey FIDO2 Security Dongle', 'category': 'Cybersecurity Peripherals', 'cost': 22.0, 'price': 89.0, 'sku': 'SNT-FIDO2-PRO'},
    {'name': 'CipherVault 4TB Hardware Encrypted SSD', 'category': 'Cybersecurity Peripherals', 'cost': 160.0, 'price': 450.0, 'sku': 'CV-4TB-ENC'},
]

CUSTOMERS_DEF = [
    {'name': 'Apex Systems Global', 'code': 'CUST-APX-01', 'email': 'procurement@apexsys.com', 'region': 'North America', 'segment': 'Enterprise'},
    {'name': 'AuraTech Labs', 'code': 'CUST-AUR-02', 'email': 'billing@auratech.io', 'region': 'Europe', 'segment': 'Enterprise'},
    {'name': 'Hyperion Robotics', 'code': 'CUST-HYP-03', 'email': 'supply@hyperionrobotics.de', 'region': 'Europe', 'segment': 'Premium'},
    {'name': 'Starlight Ventures', 'code': 'CUST-STA-04', 'email': 'admin@starlight.sg', 'region': 'Asia-Pacific', 'segment': 'Enterprise'},
    {'name': 'Nova Computing Inc', 'code': 'CUST-NOV-05', 'email': 'purchasing@novacomputing.com', 'region': 'North America', 'segment': 'Standard'},
    {'name': 'Delta Wave Innovations', 'code': 'CUST-DEL-06', 'email': 'finance@deltawave.jp', 'region': 'Asia-Pacific', 'segment': 'Premium'},
    {'name': 'Vanguard Cyber Defense', 'code': 'CUST-VAN-07', 'email': 'secops@vanguardcyber.uk', 'region': 'Europe', 'segment': 'Enterprise'},
    {'name': 'Zenith Digital Solutions', 'code': 'CUST-ZEN-08', 'email': 'orders@zenithds.com', 'region': 'North America', 'segment': 'Standard'},
]

def seed_demo_data(user: User, count: int = 150):
    """
    Populates database with rich synthetic demo data spanning 90 days.
    """
    # 1. Categories
    cat_objs = {}
    for c_def in CATEGORIES_DEF:
        cat = Category.query.filter_by(user_id=user.id, name=c_def['name']).first()
        if not cat:
            cat = Category(
                user_id=user.id,
                name=c_def['name'],
                slug=c_def['slug'],
                description=c_def['desc'],
                color_code=c_def['color']
            )
            db.session.add(cat)
            db.session.flush()
        cat_objs[c_def['name']] = cat

    # 2. Platforms
    plat_objs = {}
    for p_def in PLATFORMS_DEF:
        plat = Platform.query.filter_by(user_id=user.id, name=p_def['name']).first()
        if not plat:
            plat = Platform(
                user_id=user.id,
                name=p_def['name'],
                slug=p_def['slug'],
                icon=p_def['icon'],
                color=p_def['color']
            )
            db.session.add(plat)
            db.session.flush()
        plat_objs[p_def['name']] = plat

    # 3. Products
    prod_objs = []
    for pr_def in PRODUCTS_DEF:
        prod = Product.query.filter_by(user_id=user.id, sku=pr_def['sku']).first()
        if not prod:
            cat_obj = cat_objs.get(pr_def['category'])
            prod = Product(
                user_id=user.id,
                category_id=cat_obj.id if cat_obj else None,
                name=pr_def['name'],
                sku=pr_def['sku'],
                unit_cost=pr_def['cost'],
                selling_price=pr_def['price'],
                description=f"High performance product in category {pr_def['category']}"
            )
            db.session.add(prod)
            db.session.flush()
        prod_objs.append(prod)

    # 4. Customers
    cust_objs = []
    for cu_def in CUSTOMERS_DEF:
        cust = Customer.query.filter_by(user_id=user.id, customer_code=cu_def['code']).first()
        if not cust:
            cust = Customer(
                user_id=user.id,
                customer_code=cu_def['code'],
                name=cu_def['name'],
                email=cu_def['email'],
                region=cu_def['region'],
                segment=cu_def['segment']
            )
            db.session.add(cust)
            db.session.flush()
        cust_objs.append(cust)

    # 5. Sales Transactions
    today = date.today()
    threshold = user.premium_threshold or 500.0
    statuses = ['Completed', 'Completed', 'Completed', 'Completed', 'Pending', 'Returned']

    for i in range(1, count + 1):
        days_ago = random.randint(0, 89)
        order_date = today - timedelta(days=days_ago)
        
        product = random.choice(prod_objs)
        customer = random.choice(cust_objs)
        platform = random.choice(list(plat_objs.values()))
        category = Category.query.get(product.category_id) if product.category_id else None

        qty = random.choices([1, 2, 3, 4, 5, 8], weights=[50, 25, 12, 7, 4, 2])[0]
        discount = round(random.choice([0, 0, 10, 25, 50, 100]), 2)
        shipping = round(random.choice([0, 15, 25, 45]), 2)
        tax = round((product.selling_price * qty) * 0.08, 2)
        
        status = random.choice(statuses)

        tx_id = f"NX-{order_date.strftime('%Y%m%d')}-{random.randint(1000, 9999)}"

        sale = Sale(
            transaction_id=tx_id,
            user_id=user.id,
            order_date=order_date,
            product_id=product.id,
            product_name=product.name,
            category_id=category.id if category else None,
            category_name=category.name if category else 'General',
            platform_id=platform.id,
            platform_name=platform.name,
            customer_id=customer.id,
            customer_name=customer.name,
            region=customer.region,
            quantity=qty,
            unit_price=product.selling_price,
            unit_cost=product.unit_cost,
            discount_amount=discount,
            shipping_fee=shipping,
            tax_amount=tax,
            status=status,
            is_demo=True,
            notes='Synthetic DEMO record for testing & academic presentation'
        )
        sale.calculate_financials(premium_threshold=threshold)
        db.session.add(sale)

    # 6. Notifications
    notifs = [
        Notification(
            user_id=user.id,
            title='High-Value Sales Surge Detected',
            message='Premium sales exceeded 35% of total revenue over the last 14 days.',
            category='milestone',
            severity='medium',
            link='/sales/premium'
        ),
        Notification(
            user_id=user.id,
            title='AI Anomaly Alert: Margin Dip',
            message='High shipping fees on eBay Commercial decreased profit margins by 4.2%.',
            category='anomaly',
            severity='high',
            link='/ai/anomalies'
        ),
        Notification(
            user_id=user.id,
            title='Monthly Revenue Target on Track',
            message='Achieved 78% of your monthly $100,000 revenue target with 8 days remaining.',
            category='info',
            severity='low',
            link='/tools/goals'
        )
    ]
    db.session.add_all(notifs)

    # 7. Business Goals
    goal1 = BusinessGoal(
        user_id=user.id,
        title='Q4 Total Revenue Milestone',
        metric_type='revenue',
        target_value=150000.0,
        current_value=118500.0,
        period='Monthly',
        start_date=today - timedelta(days=20),
        end_date=today + timedelta(days=10),
        status='In Progress'
    )
    goal2 = BusinessGoal(
        user_id=user.id,
        title='High-Value Transactions Target',
        metric_type='premium_count',
        target_value=80.0,
        current_value=64.0,
        period='Monthly',
        start_date=today - timedelta(days=20),
        end_date=today + timedelta(days=10),
        status='In Progress'
    )
    db.session.add_all([goal1, goal2])

    db.session.commit()
    return count

def clear_demo_data(user_id: int):
    """
    Safely deletes only records marked as DEMO DATA, preserving legitimate user data.
    """
    deleted_sales = Sale.query.filter_by(user_id=user_id, is_demo=True).delete()
    db.session.commit()
    return deleted_sales
