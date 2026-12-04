# Formulaire de pré-inscription [Source : TP 5 — FlaskForm, HiddenField]
"""Formulaires de la programmation."""
from flask_wtf import FlaskForm
from wtforms import HiddenField


class FormInscription(FlaskForm):
    """Formulaire inscription."""
    id_evenement = HiddenField('id_evenement')
