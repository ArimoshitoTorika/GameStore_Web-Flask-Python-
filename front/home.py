from flask import render_template
from product import products as pro
from . import front_bp


@front_bp.route('/')
@front_bp.route('/home')
def home():
    return render_template('frontend/index.html', products=pro)
