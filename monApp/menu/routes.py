"""Routes de l'accueil."""
from flask import render_template
from . import menu_bp


@menu_bp.route('/')
@menu_bp.route('/index/')
def index():
    """Affiche la page d'accueil."""
    return render_template("index.html", title="Fest'IUT'O")
