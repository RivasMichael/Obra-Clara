from flask import Blueprint

bp = Blueprint("obras", __name__, url_prefix="/obras")
from app.obras import routes
