"""Blueprint de la programmation."""
from flask import Blueprint

programmation_bp = Blueprint('programmation', __name__, template_folder='templates')
from . import routes
