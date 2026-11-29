# Formulaire de pré-inscription [Source : TP 5 — FlaskForm, HiddenField]
from flask_wtf import FlaskForm
from wtforms import HiddenField


class FormInscription(FlaskForm):
    id_evenement = HiddenField('id_evenement')
