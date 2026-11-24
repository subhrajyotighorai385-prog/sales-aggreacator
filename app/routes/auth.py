from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from app import db
from app.models.user import User
from app.models.category import Category
from app.models.platform import Platform
from app.services.demo_data import seed_demo_data

auth_bp = Blueprint('auth', __name__)

DEFAULT_PLATFORMS = ['Amazon Business', 'Shopify Plus', 'Flipkart Enterprise', 'eBay Commercial', 'Direct Store']
DEFAULT_CATEGORIES = ['Enterprise Hardware', 'AI Software & SaaS', 'High-End Electronics', 'Luxury Chronographs', 'General']

def init_user_defaults(user: User):
    """Initializes standard platforms and categories for newly registered user."""
    for p_name in DEFAULT_PLATFORMS:
        p = Platform(user_id=user.id, name=p_name, slug=p_name.lower().replace(' ', '-'))
        db.session.add(p)
    for c_name in DEFAULT_CATEGORIES:
        c = Category(user_id=user.id, name=c_name, slug=c_name.lower().replace(' ', '-'))
        db.session.add(c)
    db.session.commit()

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        full_name = request.form.get('full_name', '').strip()
        business_name = request.form.get('business_name', '').strip()
        load_demo = bool(request.form.get('load_demo'))

        if not username or not email or not password:
            flash('All required fields must be filled.', 'danger')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')

        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/register.html')

        if User.query.filter_by(username=username).first():
            flash('Username is already taken. Please choose another.', 'warning')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('An account with this email already exists.', 'warning')
            return render_template('auth/register.html')

        user = User(
            username=username,
            email=email,
            full_name=full_name or username.title(),
            business_name=business_name or 'Nexus Commerce Group',
            premium_threshold=500.0
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        init_user_defaults(user)

        if load_demo:
            seed_demo_data(user, count=150)
            flash('Account created successfully with rich synthetic demo data!', 'success')
        else:
            flash('Account registered successfully! Welcome to Sales Nexus.', 'success')

        login_user(user)
        return redirect(url_for('dashboard.index'))

    return render_template('auth/register.html')

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard.index'))

    if request.method == 'POST':
        login_input = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        remember = bool(request.form.get('remember'))

        user = User.query.filter(
            (User.username == login_input) | (User.email == login_input.lower())
        ).first()

        if user and user.check_password(password):
            login_user(user, remember=remember)
            flash(f'Welcome back, {user.full_name}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page) if next_page else redirect(url_for('dashboard.index'))
        else:
            flash('Invalid username/email or password.', 'danger')

    return render_template('auth/login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been securely signed out.', 'info')
    return redirect(url_for('main.index'))

@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name', current_user.full_name).strip()
        current_user.business_name = request.form.get('business_name', current_user.business_name).strip()
        current_user.currency = request.form.get('currency', current_user.currency)
        
        # Threshold update
        try:
            th = float(request.form.get('premium_threshold', current_user.premium_threshold))
            current_user.premium_threshold = th
        except ValueError:
            pass

        new_pass = request.form.get('new_password')
        if new_pass:
            if len(new_pass) >= 6:
                current_user.set_password(new_pass)
                flash('Password updated successfully.', 'success')
            else:
                flash('Password must be at least 6 characters.', 'warning')

        db.session.commit()
        flash('Profile settings saved.', 'success')
        return redirect(url_for('auth.profile'))

    return render_template('auth/profile.html')
