"""Formulaires des artistes."""
from flask_wtf import FlaskForm


class FavoriForm(FlaskForm):
    """Formulaire favori."""
    # aucun champ : le formulaire sert seulement à vérifier le jeton CSRF du bouton « favori »
