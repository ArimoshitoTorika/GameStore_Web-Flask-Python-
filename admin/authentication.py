from flask import render_template, request, redirect, session
from werkzeug.security import check_password_hash
from models import User
from . import admin_bp


@admin_bp.before_app_request
def require_admin_login():
    if request.path.startswith('/admin') and request.path != '/admin/login':
        if not session.get('admin_logged_in'):
            return redirect('/admin/login')


@admin_bp.route('/')
def admin_root():
    return redirect('/admin/dashboard')


@admin_bp.route('/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        user = User.query.filter_by(username=username).first()
        if not user:
            user = User.query.filter_by(email=username).first()

        if user and check_password_hash(user.password, password):
            session.permanent = True
            session['admin_logged_in'] = True
            session['admin_user_id'] = user.id
            session['admin_username'] = user.username
            session['user_id'] = user.id
            session['username'] = user.username
            return redirect('/admin/dashboard')
        else:
            return render_template('/admin/login.html', error="Invalid username or password.")

    if session.get('admin_logged_in'):
        return redirect('/admin/dashboard')
    return render_template('/admin/login.html')


@admin_bp.route('/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    session.pop('admin_user_id', None)
    session.pop('admin_username', None)
    session.pop('user_id', None)
    session.pop('username', None)
    return redirect('/admin/login')
