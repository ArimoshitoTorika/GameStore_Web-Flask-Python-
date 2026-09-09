from extension import db


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    pfp = db.Column(db.String(120), nullable=True)
    pfp_original = db.Column(db.String(255), nullable=True)
    pfp_thumb = db.Column(db.String(255), nullable=True)
    username = db.Column(db.String(80), nullable=False)
    password = db.Column(db.String(80), nullable=False)
    role = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), nullable=False, unique=True)

    @property
    def avatar_url(self):
        return self.pfp_thumb or self.pfp or self.pfp_original or '/static/admin/assets/img/user.png'

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'role': self.role,
            'pfp': self.pfp,
            'pfp_original': self.pfp_original,
            'pfp_thumb': self.pfp_thumb,
            'avatar_url': self.avatar_url,
        }

