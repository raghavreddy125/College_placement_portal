from flask import Blueprint

# Create a Blueprint for authentication
auth_bp = Blueprint('auth', __name__)

# Import routes so they register with the blueprint
from . import routes
