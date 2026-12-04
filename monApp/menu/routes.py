"""Routes de l'accueil."""
from flask import render_template
from monApp.models import Groupe
from . import menu_bp

# artistes mis en avant sur l'accueil ; un nom absent de la base est simplement ignoré
TETES_D_AFFICHE = ("Angèle", "Stromae", "Daft Punk")


@menu_bp.route('/')
@menu_bp.route('/index/')
def index():
    """Affiche la page d'accueil."""
    lesArtistes = Groupe.query.filter(Groupe.nom_groupe.in_(TETES_D_AFFICHE)).order_by(Groupe.nom_groupe).all()
    return render_template("index.html", title="Fest'IUT'O", artistes=lesArtistes)
