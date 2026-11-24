from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from flask_login import login_required, current_user
from datetime import datetime, date
from app import db
from app.models.sales import Sale
from app.models.product import Product
from app.models.category import Category
from app.models.platform import Platform
from app.services.aggregation import aggregate_sales_metrics, benchmark_comprehension_vs_loop
from app.services.report_generator import generate_csv_report, generate_excel_report
from app.config import Config

sales_bp = Blueprint('sales', __name__)

@sales_bp.route('/explorer')
@login_required
def explorer():
    page = request.args.get('page', 1, type=int)
    search_q = request.args.get('q', '').strip()
    platform_f = request.args.get('platform', '')
    category_f = request.args.get('category', '')
    status_f = request.args.get('status', '')
    premium_f = request.args.get('premium', '')

    query = Sale.query.filter_by(user_id=current_user.id)

    if search_q:
        query = query.filter(
            (Sale.transaction_id.ilike(f'%{search_q}%')) |
            (Sale.product_name.ilike(f'%{search_q}%')) |
            (Sale.customer_name.ilike(f'%{search_q}%'))
        )
    if platform_f and platform_f != 'All':
        query = query.filter(Sale.platform_name == platform_f)
    if category_f and category_f != 'All':
        query = query.filter(Sale.category_name == category_f)
    if status_f and status_f != 'All':
        query = query.filter(Sale.status == status_f)
    if premium_f == 'true':
        query = query.filter(Sale.is_premium == True)
    elif premium_f == 'false':
        query = query.filter(Sale.is_premium == False)

    pagination = query.order_by(Sale.order_date.desc(), Sale.id.desc()).paginate(
        page=page, per_page=15, error_out=False
    )

    platforms = Platform.query.filter_by(user_id=current_user.id).all()
    categories = Category.query.filter_by(user_id=current_user.id).all()

    return render_template(
        'sales/explorer.html',
        pagination=pagination,
        sales=pagination.items,
        platforms=platforms,
        categories=categories,
        search_q=search_q,
        platform_f=platform_f,
        category_f=category_f,
        status_f=status_f,
        premium_f=premium_f
    )

@sales_bp.route('/premium')
@login_required
def premium_aggregation():
    """
    Academic centerpiece: Interactive High-Value Sales Extraction powered
    by Python List Comprehensions.
    """
    custom_threshold = request.args.get('threshold', type=float)
    threshold = custom_threshold if custom_threshold is not None else (current_user.premium_threshold or 500.0)

    # Fetch all user sales
    all_sales = Sale.query.filter_by(user_id=current_user.id).all()

    # Process using Python List Comprehensions engine
    aggregation_results = aggregate_sales_metrics(all_sales, threshold=threshold)

    # Run academic benchmark on transaction amounts
    amounts = [s.net_revenue for s in all_sales]
    benchmark = benchmark_comprehension_vs_loop(amounts, threshold=threshold, iterations=100) if amounts else {}

    return render_template(
        'sales/premium.html',
        agg=aggregation_results,
        benchmark=benchmark,
        threshold=threshold
    )

@sales_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add_sale():
    if request.method == 'POST':
        tx_id = request.form.get('transaction_id', '').strip()
        order_date_str = request.form.get('order_date')
        product_name = request.form.get('product_name', '').strip()
        category_name = request.form.get('category_name', 'General').strip()
        platform_name = request.form.get('platform_name', 'Direct').strip()
        customer_name = request.form.get('customer_name', 'Guest').strip()
        region = request.form.get('region', 'Global').strip()
        
        try:
            quantity = int(request.form.get('quantity', 1))
            unit_price = float(request.form.get('unit_price', 0.0))
            unit_cost = float(request.form.get('unit_cost', 0.0))
            discount = float(request.form.get('discount_amount', 0.0))
            shipping = float(request.form.get('shipping_fee', 0.0))
            tax = float(request.form.get('tax_amount', 0.0))
            order_date = datetime.strptime(order_date_str, '%Y-%m-%d').date() if order_date_str else date.today()
        except ValueError:
            flash('Invalid numeric or date values. Please check your entries.', 'danger')
            return redirect(url_for('sales.add_sale'))

        if not tx_id:
            tx_id = f"NX-{date.today().strftime('%Y%m%d')}-{int(datetime.utcnow().timestamp()) % 10000}"

        # Check duplicates
        existing = Sale.query.filter_by(user_id=current_user.id, transaction_id=tx_id).first()
        if existing:
            flash(f'Transaction ID {tx_id} already exists. Please use a unique ID.', 'warning')
            return redirect(url_for('sales.add_sale'))

        sale = Sale(
            transaction_id=tx_id,
            user_id=current_user.id,
            order_date=order_date,
            product_name=product_name or 'Standard Item',
            category_name=category_name,
            platform_name=platform_name,
            customer_name=customer_name,
            region=region,
            quantity=max(1, quantity),
            unit_price=max(0.0, unit_price),
            unit_cost=max(0.0, unit_cost),
            discount_amount=max(0.0, discount),
            shipping_fee=max(0.0, shipping),
            tax_amount=max(0.0, tax),
            status=request.form.get('status', 'Completed'),
            notes=request.form.get('notes', '')
        )
        sale.calculate_financials(premium_threshold=current_user.premium_threshold or 500.0)

        db.session.add(sale)
        db.session.commit()

        tier_badge = "High-Value Premium" if sale.is_premium else "Standard"
        flash(f'Sale {sale.transaction_id} saved successfully! [{tier_badge} Tier, Net: ${sale.net_revenue:,.2f}]', 'success')
        return redirect(url_for('sales.explorer'))

    platforms = Platform.query.filter_by(user_id=current_user.id).all()
    categories = Category.query.filter_by(user_id=current_user.id).all()
    products = Product.query.filter_by(user_id=current_user.id).all()

    return render_template('sales/add_sale.html', platforms=platforms, categories=categories, products=products)

@sales_bp.route('/quick-add', methods=['POST'])
@login_required
def quick_add():
    product_name = request.form.get('product_name', 'Quick Item').strip()
    platform_name = request.form.get('platform_name', 'Direct Store').strip()
    quantity = int(request.form.get('quantity', 1))
    unit_price = float(request.form.get('unit_price', 0.0))
    unit_cost = float(request.form.get('unit_cost', unit_price * 0.6))

    tx_id = f"QCK-{int(datetime.utcnow().timestamp())}"
    sale = Sale(
        transaction_id=tx_id,
        user_id=current_user.id,
        order_date=date.today(),
        product_name=product_name,
        platform_name=platform_name,
        quantity=max(1, quantity),
        unit_price=unit_price,
        unit_cost=unit_cost,
        status='Completed'
    )
    sale.calculate_financials(premium_threshold=current_user.premium_threshold or 500.0)
    db.session.add(sale)
    db.session.commit()

    flash(f'Quick Sale recorded! Revenue: ${sale.net_revenue:,.2f}', 'success')
    return redirect(request.referrer or url_for('dashboard.index'))

@sales_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_sale(id):
    sale = Sale.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    if request.method == 'POST':
        sale.product_name = request.form.get('product_name', sale.product_name).strip()
        sale.category_name = request.form.get('category_name', sale.category_name).strip()
        sale.platform_name = request.form.get('platform_name', sale.platform_name).strip()
        sale.quantity = int(request.form.get('quantity', sale.quantity))
        sale.unit_price = float(request.form.get('unit_price', sale.unit_price))
        sale.unit_cost = float(request.form.get('unit_cost', sale.unit_cost))
        sale.discount_amount = float(request.form.get('discount_amount', sale.discount_amount))
        sale.shipping_fee = float(request.form.get('shipping_fee', sale.shipping_fee))
        sale.status = request.form.get('status', sale.status)
        
        sale.calculate_financials(premium_threshold=current_user.premium_threshold or 500.0)
        db.session.commit()
        flash('Transaction updated successfully.', 'success')
        return redirect(url_for('sales.explorer'))

    platforms = Platform.query.filter_by(user_id=current_user.id).all()
    categories = Category.query.filter_by(user_id=current_user.id).all()
    return render_template('sales/edit_sale.html', sale=sale, platforms=platforms, categories=categories)

@sales_bp.route('/delete/<int:id>', methods=['POST'])
@login_required
def delete_sale(id):
    sale = Sale.query.filter_by(id=id, user_id=current_user.id).first_or_404()
    db.session.delete(sale)
    db.session.commit()
    flash(f'Transaction {sale.transaction_id} deleted.', 'info')
    return redirect(url_for('sales.explorer'))

@sales_bp.route('/export/csv')
@login_required
def export_csv():
    premium_only = request.args.get('premium') == 'true'
    filename = generate_csv_report(current_user.id, report_title="Sales_Nexus_Transactions", premium_only=premium_only)
    return send_from_directory(Config.REPORTS_FOLDER, filename, as_attachment=True)

@sales_bp.route('/export/excel')
@login_required
def export_excel():
    premium_only = request.args.get('premium') == 'true'
    filename = generate_excel_report(current_user.id, report_title="Sales_Nexus_Financials", premium_only=premium_only)
    return send_from_directory(Config.REPORTS_FOLDER, filename, as_attachment=True)
