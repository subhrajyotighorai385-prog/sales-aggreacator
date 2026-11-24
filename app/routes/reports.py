from flask import Blueprint, render_template, request, redirect, url_for, flash, send_from_directory
from flask_login import login_required, current_user
from app.config import Config
from app.models.report import ReportRecord
from app.services.report_generator import generate_pdf_report, generate_excel_report, generate_csv_report

reports_bp = Blueprint('reports', __name__)

@reports_bp.route('/')
@login_required
def index():
    records = ReportRecord.query.filter_by(user_id=current_user.id).order_by(ReportRecord.created_at.desc()).all()
    return render_template('reports/index.html', reports=records)

@reports_bp.route('/generate', methods=['POST'])
@login_required
def generate():
    report_type = request.form.get('report_type', 'executive')
    fmt = request.form.get('format', 'pdf').lower()
    title = request.form.get('title', 'Sales Nexus Intelligence Briefing').strip()

    if fmt == 'pdf':
        filename = generate_pdf_report(user_id=current_user.id, report_title=title)
    elif fmt == 'xlsx':
        premium_only = (report_type == 'premium')
        filename = generate_excel_report(user_id=current_user.id, report_title=title, premium_only=premium_only)
    else:
        premium_only = (report_type == 'premium')
        filename = generate_csv_report(user_id=current_user.id, report_title=title, premium_only=premium_only)

    flash(f"Report '{title}' generated successfully!", 'success')
    return redirect(url_for('reports.index'))

@reports_bp.route('/download/<filename>')
@login_required
def download(filename):
    return send_from_directory(Config.REPORTS_FOLDER, filename, as_attachment=True)
