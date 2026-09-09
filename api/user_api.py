from flask import jsonify
from models import User
from . import api_bp


def serialize_user(user):
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role,
        "pfp": user.pfp,
        "avatar_url": user.avatar_url,
    }


@api_bp.get('/users')
def get_users():
    users = User.query.all()
    return jsonify([serialize_user(u) for u in users]), 200


@api_bp.get('/users/<int:user_id>')
def get_user_by_id(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(serialize_user(user)), 200