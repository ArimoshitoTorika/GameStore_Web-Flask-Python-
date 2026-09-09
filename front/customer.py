from flask import render_template, request, redirect, session
from werkzeug.security import check_password_hash
from models import User
from . import front_bp


@front_bp.app_context_processor
def inject_user():
    current_user = None
    user_id = session.get('admin_user_id') or session.get('user_id')
    if user_id:
        current_user = User.query.get(user_id)
    return dict(current_user=current_user)


@front_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        user = User.query.filter_by(email=email).first()
        if not user:
            user = User.query.filter_by(username=email).first()

        if user and check_password_hash(user.password, password):
            session.permanent = True
            session['user_id'] = user.id
            session['username'] = user.username
            if user.role == 'Admin':
                session['admin_logged_in'] = True
                session['admin_user_id'] = user.id
                session['admin_username'] = user.username
            return redirect('/home')
        else:
            return render_template('frontend/login.html', error="Invalid email or password.")
    return render_template('frontend/login.html')


@front_bp.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    session.pop('admin_logged_in', None)
    session.pop('admin_user_id', None)
    session.pop('admin_username', None)
    return redirect('/home')


@front_bp.route('/create-account')
def create_account():
    return render_template('frontend/create-account.html')


@front_bp.route('/forgot-password')
def forgot_password():
    return render_template('frontend/forgot-password.html')


@front_bp.route('/account')
def account():
    if not session.get('user_id') and not session.get('admin_user_id'):
        return redirect('/login')
    return render_template('frontend/account.html')
