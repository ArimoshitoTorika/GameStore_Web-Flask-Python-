from flask import render_template
from . import admin_bp


@admin_bp.get('/dashboard')
def dashboard():
    module = 'dashboard'
    return render_template('/admin/contents/dashboard.html', module=module)
