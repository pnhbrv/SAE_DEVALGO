from flask_wtf import FlaskForm
from wtforms import DateTimeLocalField, HiddenField, IntegerField, StringField, TextAreaField
from wtforms.validators import DataRequired, NumberRange, Optional
from wtforms_sqlalchemy.fields import QuerySelectField
from monApp.models import StyleMusical


def tous_les_styles():
    return StyleMusical.query.order_by(StyleMusical.libelle_style).all()


class FormGroupe(FlaskForm):
    id_groupe = HiddenField('id_groupe')
    nom_groupe = StringField('Nom du groupe', validators=[DataRequired()])
    style = QuerySelectField('Style musical', query_factory=tous_les_styles, get_label='libelle_style',
                             allow_blank=True, blank_text='-- Choisir un style --')
    description = TextAreaField('Description')
    liens_photos = StringField('Lien de la photo')
    liens_reseaux_sociaux = StringField('Lien du réseau social')
    liens_videos = StringField('Lien de la vidéo')
    date_heure_arrivee = DateTimeLocalField("Date et heure d'arrivée", format='%Y-%m-%dT%H:%M',
                                            validators=[Optional()])
    date_heure_depart = DateTimeLocalField('Date et heure de départ', format='%Y-%m-%dT%H:%M',
                                           validators=[Optional()])


class FormHebergement(FlaskForm):
    id_hebergement = HiddenField('id_hebergement')
    nom_hebergement = StringField('Nom Hebergement :', validators=[DataRequired()])
    adresse = StringField('Adresse :', validators=[DataRequired()])
    capacite_places_par_jour = IntegerField('Capacité :', validators=[DataRequired(), NumberRange(min=1)])
