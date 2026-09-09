from flask import Flask

from config import Config
from extension import db, migrate
from front import front_bp
from admin import admin_bp
from api import api_bp

app = Flask(__name__)
app.config.from_object(Config)

db.init_app(app)
migrate.init_app(app, db)

app.register_blueprint(front_bp, url_prefix="/")
app.register_blueprint(admin_bp, url_prefix="/admin")
app.register_blueprint(api_bp, url_prefix="/api")

# load model

import models


def fallback_url_for(error, endpoint, values):
    for ep in app.url_map.iter_rules():
        if ep.endpoint.endswith('.' + endpoint):
            return app.url_for(ep.endpoint, **values)
    raise error


app.url_build_error_handlers.append(fallback_url_for)


if __name__ == '__main__':
    app.run()
