"""
SALES NEXUS - Multi-Format Data Import & Cleaning Engine
Parses CSV and Excel files, maps flexible column headers (handling currency tags like INR, USD),
validates types, detects duplicates, and imports records with financial calculations.
"""

import os
import re
import math
import numpy as np
import pandas as pd
from datetime import datetime, date
from typing import Dict, Any, List, Tuple
from app import db
from app.models.sales import Sale
from app.models.platform import Platform
from app.models.category import Category
from app.models.import_batch import ImportBatch

COLUMN_SYNONYMS = {
    'transaction_id': ['transaction_id', 'order_id', 'tx_id', 'order id', 'invoice_no', 'invoice', 'id'],
    'order_date': ['order_date', 'date', 'order date', 'transaction_date', 'timestamp', 'created_at'],
    'product_name': ['product_name', 'product', 'item', 'item_name', 'product title', 'title'],
    'category_name': ['category_name', 'category', 'department', 'type'],
    'platform_name': ['platform_name', 'platform', 'channel', 'marketplace', 'source'],
    'customer_name': ['customer_name', 'customer_id', 'customer', 'client', 'buyer', 'buyer_name'],
    'region': ['region', 'country', 'state', 'location', 'territory', 'city'],
    'quantity': ['quantity', 'qty', 'units', 'count', 'amount_sold'],
    'unit_price': ['unit_selling_price', 'selling_price', 'unit_price', 'price', 'unit selling price', 'rate', 'mrp'],
    'unit_cost': ['product_cost_per_unit', 'cost_per_unit', 'product_cost', 'unit_cost', 'cost', 'cogs', 'base_cost'],
    'discount_amount': ['discount', 'discount_amount', 'rebate', 'promo_discount'],
    'shipping_fee': ['shipping_cost', 'shipping_fee', 'shipping', 'freight', 'delivery_fee'],
    'tax_amount': ['tax', 'tax_amount', 'vat', 'gst'],
    'gross_revenue': ['gross_revenue', 'gross_sales', 'total_revenue', 'gross_amount'],
    'net_revenue': ['net_revenue', 'net_sales', 'net_amount', 'final_amount', 'realized_revenue'],
    'total_cost': ['total_product_cost', 'total_cost', 'total_cogs'],
    'profit': ['profit', 'net_profit', 'margin_amount', 'gain'],
    'profit_margin': ['profit_margin', 'margin_pct', 'margin_percentage'],
    'status': ['order_status', 'status', 'delivery_status', 'fulfillment_status'],
    'is_premium': ['premium_sale', 'is_premium', 'premium', 'high_value']
}

def safe_float(val, default=0.0) -> float:
    """Converts a value safely to float, converting None or NaN to default."""
    if val is None or pd.isna(val):
        return float(default)
    try:
        f = float(val)
        return float(default) if (math.isnan(f) or math.isinf(f)) else f
    except (ValueError, TypeError):
        return float(default)

def safe_int(val, default=1) -> int:
    """Converts a value safely to int, converting None or NaN to default."""
    if val is None or pd.isna(val):
        return int(default)
    try:
        f = float(val)
        return int(default) if (math.isnan(f) or math.isinf(f)) else int(f)
    except (ValueError, TypeError):
        return int(default)

def normalize_col_name(c: str) -> str:
    """Strips parentheses, currency indicators, and special chars for robust matching."""
    s = re.sub(r'\(.*?\)', '', str(c))
    return s.strip().lower().replace('-', '_').replace(' ', '_')

def detect_column_mapping(df_columns: List[str]) -> Dict[str, str]:
    """Auto-detects closest matching standard column name for each provided raw column header."""
    mapping = {}
    normalized_cols = {normalize_col_name(col): col for col in df_columns}

    for standard_key, synonyms in COLUMN_SYNONYMS.items():
        for syn in synonyms:
            syn_norm = normalize_col_name(syn)
            if syn_norm in normalized_cols:
                mapping[standard_key] = normalized_cols[syn_norm]
                break

    return mapping

def inspect_and_clean_file(file_path: str) -> Dict[str, Any]:
    """Analyzes an uploaded file without saving records to assess data quality and preview columns."""
    ext = os.path.splitext(file_path)[1].lower()
    try:
        if ext in ['.xlsx', '.xls']:
            df = pd.read_excel(file_path, nrows=500)
        else:
            df = pd.read_csv(file_path, nrows=500)
    except Exception as e:
        return {'success': False, 'error': f"Failed to read file: {str(e)}"}

    total_rows = len(df)
    missing_counts = df.isnull().sum().to_dict()
    total_cells = df.size
    missing_cells = df.isnull().sum().sum()
    completeness_score = round(((total_cells - missing_cells) / total_cells) * 100, 1) if total_cells else 100.0

    duplicates_count = int(df.duplicated().sum())
    mapping = detect_column_mapping(list(df.columns))
    preview_rows = df.head(5).fillna('').to_dict(orient='records')

    return {
        'success': True,
        'total_rows': total_rows,
        'columns': list(df.columns),
        'mapping': mapping,
        'missing_counts': missing_counts,
        'duplicates_count': duplicates_count,
        'completeness_score': completeness_score,
        'preview_data': preview_rows
    }

def process_and_commit_import(user_id: int, file_path: str, column_mapping: Dict[str, str], threshold: float = 500.0) -> Dict[str, Any]:
    """Reads the full dataset, normalizes records, creates missing categories/platforms, and commits sales."""
    ext = os.path.splitext(file_path)[1].lower()
    if ext in ['.xlsx', '.xls']:
        df = pd.read_excel(file_path)
    else:
        df = pd.read_csv(file_path)

    total_rows = len(df)
    success_count = 0
    failed_count = 0
    errors = []

    # Rename mapped columns
    reverse_map = {orig_col: std_key for std_key, orig_col in column_mapping.items() if orig_col in df.columns}
    df = df.rename(columns=reverse_map)

    # Track unique platforms & categories
    existing_platforms = {p.name.lower(): p for p in Platform.query.filter_by(user_id=user_id).all()}
    existing_categories = {c.name.lower(): c for c in Category.query.filter_by(user_id=user_id).all()}

    sales_to_insert = []

    for idx, row in df.iterrows():
        try:
            # 1. Transaction ID
            raw_tx = row.get('transaction_id')
            if pd.notnull(raw_tx) and str(raw_tx).strip():
                tx_id = str(raw_tx).strip()
            else:
                tx_id = f"IMP-{datetime.utcnow().strftime('%Y%m%d%H%M%S')}-{idx+1}"

            # 2. Date parsing
            raw_date = row.get('order_date')
            parsed_date = date.today()
            if pd.notnull(raw_date):
                try:
                    parsed_date = pd.to_datetime(raw_date).date()
                except Exception:
                    parsed_date = date.today()

            # 3. Product, Category, Platform, Customer
            prod_name = str(row.get('product_name') or f"Imported Item {idx+1}").strip()
            cat_name = str(row.get('category_name') or "General").strip()
            plat_name = str(row.get('platform_name') or "Direct Store").strip()
            cust_name = str(row.get('customer_name') or "Retail Buyer").strip()
            reg_name = str(row.get('region') or "Global").strip()
            order_status = str(row.get('status') or "Completed").strip()

            # 4. Numeric financials (safe float conversions)
            qty = max(1, safe_int(row.get('quantity'), 1))
            unit_price = max(0.0, safe_float(row.get('unit_price'), 0.0))
            unit_cost = max(0.0, safe_float(row.get('unit_cost'), unit_price * 0.6))
            discount = max(0.0, safe_float(row.get('discount_amount'), 0.0))
            shipping = max(0.0, safe_float(row.get('shipping_fee'), 0.0))
            tax = max(0.0, safe_float(row.get('tax_amount'), 0.0))

            # Pre-computed figures if provided in file
            gross_rev_col = safe_float(row.get('gross_revenue'), 0.0)
            net_rev_col = safe_float(row.get('net_revenue'), 0.0)
            profit_col = safe_float(row.get('profit'), 0.0)
            margin_col = safe_float(row.get('profit_margin'), 0.0)
            if 0.0 < margin_col <= 1.0:
                margin_col = round(margin_col * 100, 2)

            # Auto-create platform if missing
            if plat_name.lower() not in existing_platforms:
                new_plat = Platform(user_id=user_id, name=plat_name, slug=plat_name.lower().replace(' ', '-'))
                db.session.add(new_plat)
                db.session.flush()
                existing_platforms[plat_name.lower()] = new_plat

            # Auto-create category if missing
            if cat_name.lower() not in existing_categories:
                new_cat = Category(user_id=user_id, name=cat_name, slug=cat_name.lower().replace(' ', '-'))
                db.session.add(new_cat)
                db.session.flush()
                existing_categories[cat_name.lower()] = new_cat

            sale = Sale(
                transaction_id=tx_id,
                user_id=user_id,
                order_date=parsed_date,
                product_name=prod_name,
                category_name=cat_name,
                platform_name=plat_name,
                customer_name=cust_name,
                region=reg_name,
                quantity=qty,
                unit_price=unit_price,
                unit_cost=unit_cost,
                discount_amount=discount,
                shipping_fee=shipping,
                tax_amount=tax,
                status=order_status,
                is_demo=False
            )

            # If net revenue was already in Excel, preserve and infer unit price if zero
            if net_rev_col > 0.0:
                sale.net_revenue = round(net_rev_col, 2)
                sale.gross_revenue = round(gross_rev_col if gross_rev_col > 0 else net_rev_col, 2)
                sale.unit_price = round(unit_price if unit_price > 0 else (sale.gross_revenue / qty), 2)
                sale.total_cost = round((qty * unit_cost) + shipping, 2)
                sale.profit = round(profit_col if profit_col != 0.0 else (sale.net_revenue - sale.total_cost), 2)
                sale.profit_margin = round(margin_col if margin_col > 0 else ((sale.profit / sale.net_revenue) * 100), 2)
                sale.is_premium = bool(sale.net_revenue >= threshold)
            else:
                sale.calculate_financials(premium_threshold=threshold)

            sales_to_insert.append(sale)
            success_count += 1

        except Exception as e:
            failed_count += 1
            if len(errors) < 5:
                errors.append(f"Row {idx+1}: {str(e)}")

    if sales_to_insert:
        db.session.add_all(sales_to_insert)

    batch = ImportBatch(
        user_id=user_id,
        filename=os.path.basename(file_path),
        file_format=ext.replace('.', ''),
        total_rows=total_rows,
        successful_rows=success_count,
        failed_rows=failed_count,
        status='Completed' if failed_count == 0 else f'Completed ({failed_count} failed)',
        error_summary="; ".join(errors) if errors else 'No errors'
    )
    db.session.add(batch)
    db.session.commit()

    return {
        'total_rows': total_rows,
        'successful_rows': success_count,
        'failed_rows': failed_count,
        'errors': errors
    }
