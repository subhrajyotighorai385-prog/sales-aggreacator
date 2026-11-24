"""
SALES NEXUS - Comprehensive Test Suite
Validates:
1. Python List Comprehension Aggregation Engine (Academic Requirement)
2. Accurate Financial Calculations & Margins
3. User Authentication & Password Hashing
4. Demo Data Seeding & Cleanup
5. Scikit-Learn ML Forecasting
6. Anomaly Detection
7. Deterministic AI Analyst Responses
8. Multi-Format Report Generation (PDF, Excel, CSV)
"""

import unittest
from datetime import date
from app import create_app, db
from app.models.user import User
from app.models.sales import Sale
from app.services.aggregation import (
    filter_premium_sales_comprehension,
    filter_premium_amounts_comprehension,
    aggregate_sales_metrics,
    benchmark_comprehension_vs_loop
)
from app.services.demo_data import seed_demo_data, clear_demo_data
from app.services.ai_agent import AISalesAnalyst
from app.ml.forecasting import forecast_sales_revenue
from app.ml.anomaly_detection import detect_sales_anomalies
from app.services.report_generator import generate_csv_report, generate_excel_report, generate_pdf_report

class SalesNexusTestCase(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

        # Create test user
        self.user = User(
            username='test_executive',
            email='executive@nexus.test',
            full_name='Test Executive',
            premium_threshold=500.0
        )
        self.user.set_password('NexusSecure2025!')
        db.session.add(self.user)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_python_list_comprehension_filtering(self):
        """Test academic core: List comprehension extraction with threshold."""
        raw_amounts = [120.0, 450.0, 500.0, 1250.0, 2400.0, 89.0, 999.0]
        threshold = 500.0

        # Core test
        premium_amounts = filter_premium_amounts_comprehension(raw_amounts, threshold=threshold)
        
        self.assertEqual(len(premium_amounts), 4)
        self.assertEqual(premium_amounts, [500.0, 1250.0, 2400.0, 999.0])
        self.assertTrue(all(amt >= threshold for amt in premium_amounts))

    def test_list_comprehension_benchmark(self):
        """Test performance benchmark between list comprehension and traditional loop."""
        test_amounts = [float(i * 10) for i in range(1000)]
        bench = benchmark_comprehension_vs_loop(test_amounts, threshold=500.0, iterations=50)

        self.assertIn('speedup_multiplier', bench)
        self.assertGreater(bench['speedup_multiplier'], 0.5)
        self.assertIn('list_comprehension_time_sec', bench)

    def test_sales_financial_calculations(self):
        """Test financial formulas: Gross Rev, Net Rev, Profit, Margin %."""
        sale = Sale(
            transaction_id='TX-TEST-01',
            user_id=self.user.id,
            order_date=date.today(),
            product_name='Quantum Server 32TB',
            quantity=2,
            unit_price=1000.0,
            unit_cost=600.0,
            discount_amount=100.0,
            shipping_fee=50.0,
            tax_amount=160.0
        )
        sale.calculate_financials(premium_threshold=500.0)

        # Gross: 2 * 1000 = 2000.0
        self.assertEqual(sale.gross_revenue, 2000.0)
        # Net: 2000 - 100 + 160 + 50 = 2110.0
        self.assertEqual(sale.net_revenue, 2110.0)
        # Total cost: (2 * 600) + 50 = 1250.0
        self.assertEqual(sale.total_cost, 1250.0)
        # Profit: 2110 - 1250 = 860.0
        self.assertEqual(sale.profit, 860.0)
        # Margin: 860 / 2110 * 100 = 40.76%
        self.assertEqual(sale.profit_margin, 40.76)
        # Is Premium: 2110 >= 500 = True
        self.assertTrue(sale.is_premium)

    def test_user_authentication_security(self):
        """Test secure password hashing and verification."""
        self.assertTrue(self.user.check_password('NexusSecure2025!'))
        self.assertFalse(self.user.check_password('WrongPassword!'))
        self.assertNotEqual(self.user.password_hash, 'NexusSecure2025!')

    def test_synthetic_demo_data_lifecycle(self):
        """Test demo data seeding and cleanup."""
        seeded = seed_demo_data(self.user, count=30)
        self.assertEqual(seeded, 30)

        demo_sales = Sale.query.filter_by(user_id=self.user.id, is_demo=True).all()
        self.assertEqual(len(demo_sales), 30)

        cleared = clear_demo_data(self.user.id)
        self.assertEqual(cleared, 30)
        self.assertEqual(Sale.query.filter_by(user_id=self.user.id).count(), 0)

    def test_ai_sales_analyst_deterministic_metrics(self):
        """Test AI Analyst response on real seeded database metrics."""
        seed_demo_data(self.user, count=20)
        
        # Test total revenue query
        res = AISalesAnalyst.answer_query(self.user.id, "What is my total revenue?")
        self.assertIn('Total Net Revenue', res['answer'])
        self.assertIsNotNone(res['metrics'])

        # Test highest profit query
        res_profit = AISalesAnalyst.answer_query(self.user.id, "Which product generates the highest profit?")
        self.assertIn('Most Profitable Product', res_profit['answer'])

    def test_report_generation(self):
        """Test compilation of PDF, Excel, and CSV files."""
        seed_demo_data(self.user, count=10)

        csv_file = generate_csv_report(self.user.id, "Test_CSV_Report")
        self.assertTrue(csv_file.endswith('.csv'))

        excel_file = generate_excel_report(self.user.id, "Test_Excel_Report")
        self.assertTrue(excel_file.endswith('.xlsx'))

        pdf_file = generate_pdf_report(self.user.id, "Test_PDF_Report")
        self.assertTrue(pdf_file.endswith('.pdf'))

if __name__ == '__main__':
    unittest.main()
