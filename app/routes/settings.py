import os
import shutil
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required, current_user
from app import db
from app.models.sales import Sale
from app.services.demo_data import seed_demo_data, clear_demo_data
from app.config import Config

settings_bp = Blueprint('settings', __name__)

@settings_bp.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name', current_user.full_name).strip()
        current_user.business_name = request.form.get('business_name', current_user.business_name).strip()
        current_user.currency = request.form.get('currency', current_user.currency)
        current_user.dark_mode = bool(request.form.get('dark_mode'))
        
        try:
            new_th = float(request.form.get('premium_threshold', current_user.premium_threshold))
            current_user.premium_threshold = new_th
            
            # Recalculate is_premium flag across all existing sales
            sales = Sale.query.filter_by(user_id=current_user.id).all()
            for s in sales:
                s.is_premium = bool(s.net_revenue >= new_th)
        except ValueError:
            pass

        db.session.commit()
        flash('Settings saved and premium sales flags updated.', 'success')
        return redirect(url_for('settings.index'))

    demo_count = Sale.query.filter_by(user_id=current_user.id, is_demo=True).count()
    total_count = Sale.query.filter_by(user_id=current_user.id).count()

    return render_template(
        'settings/index.html',
        demo_count=demo_count,
        total_count=total_count
    )

@settings_bp.route('/seed-demo-data', methods=['POST'])
@login_required
def load_demo():
    count = int(request.form.get('count', 150))
    seed_demo_data(current_user, count=count)
    flash(f"Successfully generated {count} multi-channel DEMO transactions across 90 days!", 'success')
    return redirect(url_for('dashboard.index'))

@settings_bp.route('/clear-demo-data', methods=['POST'])
@login_required
def clear_demo():
    deleted = clear_demo_data(current_user.id)
    flash(f"Removed {deleted} DEMO records. Your real transaction data is intact.", 'info')
    return redirect(url_for('settings.index'))

@settings_bp.route('/backup-db')
@login_required
def backup_db():
    db_file = os.path.join(Config.project_root, 'sales_nexus.db')
    if os.path.exists(db_file):
        return send_file(db_file, as_attachment=True, download_name='sales_nexus_backup.sqlite')
    flash('Database file not found.', 'danger')
    return redirect(url_for('settings.index'))
