from flask import render_template
from product import products as pro
from helper import get_product_by_id, get_product_by_category
from . import front_bp


@front_bp.route('/products')
def products():
    return render_template('frontend/products.html', products=pro)


@front_bp.route('/product/<int:product_id>')
def product(product_id):
    prod = get_product_by_id(product_id)
    related_prod = get_product_by_category(prod['category'])
    return render_template('frontend/product.html', product=prod, related_product=related_prod)
