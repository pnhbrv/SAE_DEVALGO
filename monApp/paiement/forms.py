"""Formulaires du paiement."""
from flask_wtf import FlaskForm


class PaiementForm(FlaskForm):
    """Formulaire paiement."""
    # aucun champ : les billets sont envoyés en champs cachés, le formulaire sert au jeton CSRF
