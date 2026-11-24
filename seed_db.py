"""
SALES NEXUS - Database Initializer & Demo Data Seeder
Run this script to initialize the SQLite database with default categories,
marketplaces, and an initial executive account pre-loaded with demo data.
"""

from app import create_app, db
from app.models.user import User
from app.routes.auth import init_user_defaults
from app.services.demo_data import seed_demo_data

def init_system():
    app = create_app()
    with app.app_context():
        print("⚡ Initializing SQLite database tables...")
        db.create_all()

        # Check if default admin user exists
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            print("👤 Creating default executive user (admin / admin123)...")
            admin = User(
                username='admin',
                email='admin@salesnexus.ai',
                full_name='Executive Lead',
                business_name='Sales Nexus Enterprise Group',
                premium_threshold=500.0,
                role='Administrator'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()

            print("📦 Initializing default platforms & categories...")
            init_user_defaults(admin)

            print("📊 Seeding 150 realistic multi-channel sales across 90 days...")
            seed_demo_data(admin, count=150)
            print("✅ Default executive account created successfully!")
        else:
            print("ℹ️ Default executive account already exists.")

        print("\n" + "="*60)
        print("  🎉 SALES NEXUS READY FOR DEMONSTRATION & VIVA")
        print("  🔑 Login credentials:")
        print("     - Username: admin")
        print("     - Password: admin123")
        print("  🌐 Run server with: python run.py")
        print("="*60 + "\n")

if __name__ == '__main__':
    init_system()
