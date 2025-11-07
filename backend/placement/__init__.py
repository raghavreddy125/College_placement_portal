from flask import Blueprint

placement_bp = Blueprint('placement', __name__)

from . import routes
