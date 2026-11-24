import os
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from app.config import Config
from app.models.import_batch import ImportBatch
from app.models.sales import Sale
from app.services.data_import import inspect_and_clean_file, process_and_commit_import

imports_bp = Blueprint('imports', __name__)
ALLOWED_EXTENSIONS = {'csv', 'xlsx', 'xls'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@imports_bp.route('/csv', methods=['GET', 'POST'])
@imports_bp.route('/excel', methods=['GET', 'POST'])
@login_required
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file selected.', 'danger')
            return redirect(request.url)
            
        file = request.files['file']
        if file.filename == '':
            flash('No file selected.', 'danger')
            return redirect(request.url)

        if file and allowed_file(file.filename):
            filename = secure_filename(file.filename)
            save_path = os.path.join(Config.UPLOAD_FOLDER, filename)
            file.save(save_path)

            # Inspect data quality & auto-detect columns
            inspection = inspect_and_clean_file(save_path)
            if not inspection.get('success'):
                flash(f"Error parsing file: {inspection.get('error')}", 'danger')
                return redirect(request.url)

            # Check if user wants direct automatic import or mapping confirmation
            auto_import = request.form.get('auto_import', 'true') == 'true'
            if auto_import:
                res = process_and_commit_import(
                    user_id=current_user.id,
                    file_path=save_path,
                    column_mapping=inspection['mapping'],
                    threshold=current_user.premium_threshold or 500.0
                )
                flash(f"Successfully imported {res['successful_rows']} transactions! (Failed: {res['failed_rows']})", 'success')
                return redirect(url_for('sales.explorer'))

            return render_template('imports/mapping.html', filename=filename, inspection=inspection)
        else:
            flash('Unsupported file format. Please upload CSV or XLSX.', 'danger')

    return render_template('imports/upload.html')

@imports_bp.route('/clean')
@login_required
def clean_and_quality():
    """Data Quality Management & Cleaning Page."""
    sales = Sale.query.filter_by(user_id=current_user.id).all()
    total_records = len(sales)

    # Calculate quality metrics
    missing_customer = sum([1 for s in sales if not s.customer_name or s.customer_name == 'Guest Customer'])
    missing_category = sum([1 for s in sales if not s.category_name or s.category_name == 'General'])
    zero_prices = sum([1 for s in sales if s.unit_price <= 0])
    
    # Check duplicate transaction IDs
    tx_ids = [s.transaction_id for s in sales]
    duplicates = len(tx_ids) - len(set(tx_ids))

    valid_records = max(0, total_records - duplicates - zero_prices)
    completeness_score = round((valid_records / total_records) * 100, 1) if total_records else 100.0

    return render_template(
        'imports/clean.html',
        total_records=total_records,
        valid_records=valid_records,
        duplicates=duplicates,
        missing_customer=missing_customer,
        missing_category=missing_category,
        zero_prices=zero_prices,
        completeness_score=completeness_score
    )

@imports_bp.route('/history')
@login_required
def history():
    batches = ImportBatch.query.filter_by(user_id=current_user.id).order_by(ImportBatch.created_at.desc()).all()
    return render_template('imports/history.html', batches=batches)

@imports_bp.route('/sample-download')
@login_required
def sample_download():
    """Generates and downloads a clean sample CSV template for user testing."""
    sample_path = os.path.join(Config.SAMPLE_DATA_FOLDER, 'sales_nexus_sample_dataset.csv')
    if not os.path.exists(sample_path):
        import csv
        with open(sample_path, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['transaction_id', 'order_date', 'product_name', 'category_name', 'platform_name', 'customer_name', 'quantity', 'unit_price', 'unit_cost', 'shipping_fee', 'status'])
            w.writerow(['TX-SMPL-01', '2025-01-10', 'Neural Accelerator GPU V4', 'Enterprise Hardware', 'Amazon Business', 'Apex Global', 2, 2499.00, 1200.00, 25.00, 'Completed'])
            w.writerow(['TX-SMPL-02', '2025-01-11', 'Synthetix AI Developer Token Tier 3', 'AI Software & SaaS', 'Shopify Plus', 'AuraTech Labs', 1, 650.00, 80.00, 0.00, 'Completed'])
            w.writerow(['TX-SMPL-03', '2025-01-12', 'UltraVision 8K Monitor 34"', 'High-End Electronics', 'Direct Store', 'Nova Systems', 1, 1350.00, 650.00, 30.00, 'Completed'])
            w.writerow(['TX-SMPL-04', '2025-01-13', 'Titanium Smart Ring Gen-2', 'Luxury Chronographs', 'Flipkart Enterprise', 'Starlight Tech', 2, 299.00, 95.00, 15.00, 'Completed'])
            w.writerow(['TX-SMPL-05', '2025-01-14', 'QuantumCore Server 32TB', 'Enterprise Hardware', 'Direct Store', 'Hyperion Cyber', 1, 4200.00, 2100.00, 50.00, 'Completed'])

    return send_from_directory(Config.SAMPLE_DATA_FOLDER, 'sales_nexus_sample_dataset.csv', as_attachment=True)
