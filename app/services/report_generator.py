"""
SALES NEXUS - Multi-Format Report Generation Engine
Generates downloadable executive reports in PDF (ReportLab), Excel (OpenPyXL), and CSV.
"""

import os
import csv
from datetime import datetime, date
from typing import List, Dict, Any, Optional
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from app.config import Config
from app.models.sales import Sale
from app.models.report import ReportRecord
from app import db

def generate_csv_report(user_id: int, report_title: str = "Sales_Nexus_Report", premium_only: bool = False) -> str:
    """Exports sales transactions to a CSV file."""
    filename = f"{report_title.replace(' ', '_')}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.csv"
    filepath = os.path.join(Config.REPORTS_FOLDER, filename)

    query = Sale.query.filter_by(user_id=user_id)
    if premium_only:
        query = query.filter_by(is_premium=True)
    sales = query.order_by(Sale.order_date.desc()).all()

    with open(filepath, mode='w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([
            'Transaction ID', 'Order Date', 'Product Name', 'Category', 
            'Platform', 'Customer', 'Region', 'Quantity', 'Unit Price', 
            'Unit Cost', 'Gross Revenue', 'Net Revenue', 'Profit', 
            'Profit Margin %', 'Is Premium', 'Status'
        ])
        for s in sales:
            writer.writerow([
                s.transaction_id, s.order_date.strftime('%Y-%m-%d'), s.product_name,
                s.category_name, s.platform_name, s.customer_name, s.region,
                s.quantity, s.unit_price, s.unit_cost, s.gross_revenue,
                s.net_revenue, s.profit, s.profit_margin, 'YES' if s.is_premium else 'NO',
                s.status
            ])

    record = ReportRecord(
        user_id=user_id,
        title=report_title,
        report_type='premium' if premium_only else 'standard',
        format='csv',
        file_path=filepath,
        total_sales_included=len(sales),
        total_revenue_included=sum([s.net_revenue for s in sales])
    )
    db.session.add(record)
    db.session.commit()

    return filename

def generate_excel_report(user_id: int, report_title: str = "Sales_Nexus_Financial_Report", premium_only: bool = False) -> str:
    """Generates a styled Excel workbook with OpenPyXL."""
    filename = f"{report_title.replace(' ', '_')}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.xlsx"
    filepath = os.path.join(Config.REPORTS_FOLDER, filename)

    query = Sale.query.filter_by(user_id=user_id)
    if premium_only:
        query = query.filter_by(is_premium=True)
    sales = query.order_by(Sale.order_date.desc()).all()

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sales Analysis"

    # Header Styling
    header_fill = PatternFill(start_color="0F172A", end_color="0F172A", fill_type="solid")
    header_font = Font(name="Calibri", size=11, bold=True, color="00F0FF")
    
    headers = [
        'Transaction ID', 'Date', 'Product', 'Category', 'Platform', 
        'Customer', 'Quantity', 'Price', 'Revenue', 'Profit', 'Margin %', 'High-Value Tier'
    ]
    ws.append(headers)

    for col_num in range(1, len(headers) + 1):
        cell = ws.cell(row=1, column=col_num)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal="center", vertical="center")

    for s in sales:
        ws.append([
            s.transaction_id, s.order_date.strftime('%Y-%m-%d'), s.product_name,
            s.category_name, s.platform_name, s.customer_name, s.quantity,
            s.unit_price, s.net_revenue, s.profit, f"{s.profit_margin}%",
            'PREMIUM' if s.is_premium else 'STANDARD'
        ])

    # Auto-adjust column widths
    for col in ws.columns:
        max_len = max(len(str(cell.value or '')) for cell in col)
        col_letter = openpyxl.utils.get_column_letter(col[0].column)
        ws.column_dimensions[col_letter].width = max(max_len + 3, 12)

    wb.save(filepath)

    record = ReportRecord(
        user_id=user_id,
        title=report_title,
        report_type='premium' if premium_only else 'standard',
        format='xlsx',
        file_path=filepath,
        total_sales_included=len(sales),
        total_revenue_included=sum([s.net_revenue for s in sales])
    )
    db.session.add(record)
    db.session.commit()

    return filename

def generate_pdf_report(user_id: int, report_title: str = "Sales Nexus Executive Intelligence Report") -> str:
    """Generates a styled executive PDF briefing using ReportLab."""
    filename = f"Executive_Report_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(Config.REPORTS_FOLDER, filename)

    sales = Sale.query.filter_by(user_id=user_id).all()
    total_rev = sum([s.net_revenue for s in sales])
    total_prof = sum([s.profit for s in sales])
    premium_sales = [s for s in sales if s.is_premium]
    premium_rev = sum([s.net_revenue for s in premium_sales])

    doc = SimpleDocTemplate(filepath, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=22,
        textColor=colors.HexColor('#06b6d4'),
        spaceAfter=10
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=colors.HexColor('#64748b'),
        spaceAfter=15
    )

    elements = [
        Paragraph("SALES NEXUS // EXECUTIVE FINANCIAL BRIEFING", title_style),
        Paragraph(f"Generated on {date.today().strftime('%B %d, %Y')} | Confidential Business Intelligence", subtitle_style),
        Spacer(1, 15)
    ]

    # KPI Summary Table
    kpi_data = [
        ['Metric Name', 'Aggregated Value', 'Significance'],
        ['Gross Revenue', f"${total_rev:,.2f}", 'Total top-line channel turnover'],
        ['Net Profit', f"${total_prof:,.2f}", f"Profit margin: {round((total_prof/total_rev)*100,1) if total_rev else 0}%"],
        ['Total Transactions', f"{len(sales):,} orders", 'All processed sales orders'],
        ['High-Value Premium Sales', f"{len(premium_sales)} orders", f"${premium_rev:,.2f} ({round((premium_rev/total_rev)*100,1) if total_rev else 0}% of turnover)"]
    ]

    t = Table(kpi_data, colWidths=[180, 160, 200])
    t.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#0f172a')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#38bdf8')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#f8fafc')),
        ('GRID', (0,0), (-1,-1), 1, colors.HexColor('#e2e8f0')),
    ]))
    elements.append(t)
    elements.append(Spacer(1, 20))

    # Top Recent Transactions Table
    elements.append(Paragraph("<b>Recent Premium Transactions (Extracted via List Comprehension)</b>", styles['Heading3']))
    elements.append(Spacer(1, 8))

    sample_premium = premium_sales[:10]
    p_data = [['Tx ID', 'Date', 'Product', 'Platform', 'Revenue', 'Profit']]
    for s in sample_premium:
        p_data.append([
            s.transaction_id,
            s.order_date.strftime('%Y-%m-%d'),
            s.product_name[:24],
            s.platform_name,
            f"${s.net_revenue:,.2f}",
            f"${s.profit:,.2f}"
        ])

    if len(p_data) > 1:
        pt = Table(p_data, colWidths=[85, 75, 160, 90, 70, 60])
        pt.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1e293b')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#cbd5e1')),
        ]))
        elements.append(pt)

    doc.build(elements)

    record = ReportRecord(
        user_id=user_id,
        title=report_title,
        report_type='executive',
        format='pdf',
        file_path=filepath,
        total_sales_included=len(sales),
        total_revenue_included=total_rev
    )
    db.session.add(record)
    db.session.commit()

    return filename
