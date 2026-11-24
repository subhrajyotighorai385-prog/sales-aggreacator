from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required, current_user
from app import db
from app.models.product import Product
from app.models.category import Category
from app.models.sales import Sale

products_bp = Blueprint('products', __name__)

@products_bp.route('/')
@login_required
def index():
    products = Product.query.filter_by(user_id=current_user.id).all()
    categories = Category.query.filter_by(user_id=current_user.id).all()
    
    # Calculate performance for each product
    sales = Sale.query.filter_by(user_id=current_user.id).all()
    prod_performance = {}
    for p in products:
        p_sales = [s for s in sales if s.product_name == p.name]
        rev = sum([s.net_revenue for s in p_sales])
        prof = sum([s.profit for s in p_sales])
        units = sum([s.quantity for s in p_sales])
        prod_performance[p.id] = {
            'revenue': round(rev, 2),
            'profit': round(prof, 2),
            'units': units,
            'orders_count': len(p_sales)
        }

    return render_template(
        'products/index.html',
        products=products,
        categories=categories,
        performance=prod_performance
    )

@products_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_product():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        sku = request.form.get('sku', '').strip()
        category_id = request.form.get('category_id')
        unit_cost = float(request.form.get('unit_cost', 0.0))
        selling_price = float(request.form.get('selling_price', 0.0))
        inventory_count = int(request.form.get('inventory_count', 50))
        description = request.form.get('description', '').strip()

        if not name:
            flash('Product name is required.', 'danger')
            return redirect(url_for('products.add_product'))

        product = Product(
            user_id=current_user.id,
            name=name,
            sku=sku,
            category_id=int(category_id) if category_id else None,
            unit_cost=unit_cost,
            selling_price=selling_price,
            inventory_count=inventory_count,
            description=description
        )
        db.session.add(product)
        db.session.commit()
        flash(f'Product {product.name} created successfully.', 'success')
        return redirect(url_for('products.index'))

    categories = Category.query.filter_by(user_id=current_user.id).all()
    return render_template('products/add_product.html', categories=categories)

@products_bp.route('/performance')
@login_required
def performance():
    sales = Sale.query.filter_by(user_id=current_user.id).all()
    
    # Aggregate sales by product
    prod_data = {}
    for s in sales:
        if s.product_name not in prod_data:
            prod_data[s.product_name] = {'revenue': 0.0, 'profit': 0.0, 'units': 0, 'orders': 0}
        prod_data[s.product_name]['revenue'] += s.net_revenue
        prod_data[s.product_name]['profit'] += s.profit
        prod_data[s.product_name]['units'] += s.quantity
        prod_data[s.product_name]['orders'] += 1

    ranked = sorted(prod_data.items(), key=lambda x: x[1]['revenue'], reverse=True)

    return render_template('products/performance.html', rankings=ranked)

@products_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_product(id):
    product = Product.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(product)
    db.session.commit()
    flash(f'Product {product.name} removed.', 'info')
    return redirect(url_for('products.index'))
