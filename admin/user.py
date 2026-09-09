from datetime import datetime
import os
from PIL import Image
from flask import render_template, request, redirect, flash, current_app
from werkzeug.security import generate_password_hash
from werkzeug.utils import secure_filename

from extension import db
from models import User
from . import admin_bp

ALLOWED_EXTENSIONS = {'jpg', 'jpeg', 'png', 'webp'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def delete_user_pfp_files(pfp_original_path, pfp_thumb_path):
    for path in (pfp_original_path, pfp_thumb_path):
        if path and path.startswith('/static/'):
            full_path = os.path.join(current_app.root_path, path.lstrip('/'))
            if os.path.exists(full_path):
                try:
                    os.remove(full_path)
                except Exception as e:
                    current_app.logger.error(f"Error removing pfp file {full_path}: {e}")


def process_and_save_pfp(file_storage, username):
    if not file_storage or not file_storage.filename or file_storage.filename.strip() == '':
        return None, None

    raw_filename = file_storage.filename
    if not allowed_file(raw_filename):
        raise ValueError("Invalid file format. Allowed extensions: jpg, jpeg, png, webp")

    sec_filename = secure_filename(raw_filename)
    if '.' in sec_filename:
        image_name, ext = os.path.splitext(sec_filename)
    else:
        image_name = sec_filename
        ext = '.' + raw_filename.rsplit('.', 1)[1]

    ext_clean = ext.lstrip('.').lower()
    date_str = datetime.now().strftime('%Y%m%d')
    clean_username = secure_filename(username).lower().strip('_') or 'user'
    clean_image_name = image_name.strip('_') or 'profilephoto'
    module_str = 'user'

    orig_filename = f"og_{date_str}_{clean_username}_{module_str}_{clean_image_name}.{ext_clean}"

    # Quality=30 parameter only works for JPEG/WEBP. Force .jpg for PNG/RGBA
    thumb_ext = 'jpg' if ext_clean in ('png', 'apng') else ext_clean
    thumb_filename = f"thumb_{date_str}_{clean_username}_{module_str}_{clean_image_name}.{thumb_ext}"

    upload_dir = os.path.join(current_app.root_path, 'static', 'admin', 'user_pfp')
    os.makedirs(upload_dir, exist_ok=True)

    orig_full_path = os.path.join(upload_dir, orig_filename)
    thumb_full_path = os.path.join(upload_dir, thumb_filename)

    saved_files = []
    try:
        # Open uploaded file with Pillow
        img = Image.open(file_storage.stream)

        # 1. Save Original file (full quality, no compression change)
        orig_img = img.copy()
        if ext_clean in ('jpg', 'jpeg') and orig_img.mode in ('RGBA', 'P', 'LA'):
            orig_img = orig_img.convert('RGB')

        if ext_clean in ('jpg', 'jpeg'):
            orig_img.save(orig_full_path, format='JPEG', quality=100)
        else:
            orig_img.save(orig_full_path)
        saved_files.append(orig_full_path)

        # 2. Save Thumbnail file (quality=30, max 150x150)
        thumb_img = img.copy()
        if thumb_img.mode in ('RGBA', 'P', 'LA') or thumb_ext in ('jpg', 'jpeg'):
            thumb_img = thumb_img.convert('RGB')

        # Resize thumbnail to max 150x150
        thumb_img.thumbnail((150, 150), Image.Resampling.LANCZOS)

        if thumb_ext in ('jpg', 'jpeg'):
            thumb_img.save(thumb_full_path, format='JPEG', quality=30)
        elif thumb_ext == 'webp':
            thumb_img.save(thumb_full_path, format='WEBP', quality=30)
        else:
            thumb_img.save(thumb_full_path)
        saved_files.append(thumb_full_path)

        return f"/static/admin/user_pfp/{orig_filename}", f"/static/admin/user_pfp/{thumb_filename}"
    except Exception as e:
        for path in saved_files:
            if os.path.exists(path):
                try:
                    os.remove(path)
                except Exception:
                    pass
        raise e


@admin_bp.get('/user')
def user():
    module = 'user'
    users = User.query.all()
    return render_template('/admin/contents/user.html', module=module, users=users)


@admin_bp.get('/user/edit/<int:user_id>')
def edit_user(user_id):
    module = 'user'
    user = User.query.get_or_404(user_id)
    return render_template('/admin/contents/edit_user.html', module=module, user=user)


@admin_bp.post('/user/edit/<int:user_id>')
def do_edit_user(user_id):
    user = User.query.get_or_404(user_id)
    form = request.form
    username = form.get('username', '').strip()
    email = form.get('email', '').strip()
    role = form.get('role', '').strip()
    raw_password = form.get('new_password', '').strip()

    if username:
        user.username = username
    if email:
        user.email = email
    if role:
        user.role = role
    if raw_password:
        user.password = generate_password_hash(raw_password)

    avatar_file = request.files.get('avatar')
    new_orig_path = None
    new_thumb_path = None
    old_orig_path = None
    old_thumb_path = None

    if avatar_file and avatar_file.filename and avatar_file.filename.strip() != '':
        try:
            new_orig_path, new_thumb_path = process_and_save_pfp(avatar_file, user.username)
            old_orig_path = user.pfp_original
            old_thumb_path = user.pfp_thumb

            user.pfp_original = new_orig_path
            user.pfp_thumb = new_thumb_path
            user.pfp = new_orig_path
        except ValueError as ve:
            flash(str(ve), "danger")
            return redirect(f'/admin/user/edit/{user_id}')
        except Exception as e:
            flash(f"Failed to process profile image: {e}", "danger")
            return redirect(f'/admin/user/edit/{user_id}')

    try:
        db.session.commit()
        if old_orig_path or old_thumb_path:
            delete_user_pfp_files(old_orig_path, old_thumb_path)
    except Exception as e:
        db.session.rollback()
        if new_orig_path or new_thumb_path:
            delete_user_pfp_files(new_orig_path, new_thumb_path)
        flash("Failed to update user in database.", "danger")
        return redirect(f'/admin/user/edit/{user_id}')

    return redirect('/admin/user')


@admin_bp.get('/user/add_user')
def add_user():
    module = 'user'
    return render_template('/admin/contents/createUser.html', module=module)


@admin_bp.post('/user/add_user')
def do_add_user():
    form = request.form
    username = form.get('username', '').strip()
    email = form.get('email', '').strip()
    role = form.get('role', '').strip()
    raw_password = form.get('password', '').strip()

    if not username or not email or not role or not raw_password:
        flash("All fields are required.", "danger")
        return redirect('/admin/user/add_user')
    existing = User.query.filter_by(email=email).first()
    if existing:
        flash("Email already registered.", "danger")
        return redirect('/admin/user/add_user')

    avatar_file = request.files.get('avatar')
    pfp_orig_path = None
    pfp_thumb_path = None

    if avatar_file and avatar_file.filename and avatar_file.filename.strip() != '':
        try:
            pfp_orig_path, pfp_thumb_path = process_and_save_pfp(avatar_file, username)
        except ValueError as ve:
            flash(str(ve), "danger")
            return redirect('/admin/user/add_user')
        except Exception as e:
            flash(f"Failed to process profile image: {e}", "danger")
            return redirect('/admin/user/add_user')

    password = generate_password_hash(raw_password)
    default_pfp = '/static/admin/assets/img/user.png'
    new_user = User(
        username=username,
        email=email,
        role=role,
        password=password,
        pfp=pfp_orig_path or default_pfp,
        pfp_original=pfp_orig_path,
        pfp_thumb=pfp_thumb_path
    )
    try:
        db.session.add(new_user)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        if pfp_orig_path or pfp_thumb_path:
            delete_user_pfp_files(pfp_orig_path, pfp_thumb_path)
        flash("Failed to add user to database.", "danger")
        return redirect('/admin/user/add_user')

    return redirect('/admin/user')


@admin_bp.get('/user/confirm-delete/<int:user_id>')
def confirm_delete_user(user_id):
    module = 'user'
    user = User.query.get_or_404(user_id)
    return render_template('/admin/contents/confirm_delete_user.html', module=module, user=user)


@admin_bp.post('/user/confirm-delete/<int:user_id>')
def do_delete_user(user_id):
    user = User.query.get_or_404(user_id)
    old_orig = user.pfp_original
    old_thumb = user.pfp_thumb
    try:
        db.session.delete(user)
        db.session.commit()
        if old_orig or old_thumb:
            delete_user_pfp_files(old_orig, old_thumb)
    except Exception as e:
        db.session.rollback()
        flash("Failed to delete user.", "danger")
    return redirect('/admin/user')
