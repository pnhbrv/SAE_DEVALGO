"""Formulaires de l'administration."""
from flask_wtf import FlaskForm
from wtforms import DateField, DateTimeLocalField, HiddenField, IntegerField, SelectField, StringField, TextAreaField
from wtforms.validators import DataRequired, NumberRange, Optional
from wtforms_sqlalchemy.fields import QuerySelectField
from monApp.models import Groupe, Lieu, StyleMusical, TypeBillet


def tousLesStyles():
    """Renvoie les styles musicaux triés par libellé."""
    return StyleMusical.query.order_by(StyleMusical.libelle_style).all()


def tousLesGroupes():
    """Renvoie les groupes triés par nom."""
    return Groupe.query.order_by(Groupe.nom_groupe).all()


def tousLesLieux():
    """Renvoie les lieux triés par nom."""
    return Lieu.query.order_by(Lieu.nom_lieu).all()


def tousLesTypesBillets():
    """Renvoie les types de billets triés par prix."""
    return TypeBillet.query.order_by(TypeBillet.prix).all()


class FormAjoutBillet(FlaskForm):
    """Formulaire ajout billet."""
    type_billet = QuerySelectField('Type de billet',
                                   query_factory=tousLesTypesBillets,
                                   get_label='libelle',
                                   validators=[DataRequired()])


class FormSupprBillet(FlaskForm):
    """Formulaire suppr billet."""
    id_type_billet = HiddenField('id_type_billet')
    date_achat = HiddenField('date_achat')


class FormGroupe(FlaskForm):
    """Formulaire groupe."""
    id_groupe = HiddenField('id_groupe')
    nom_groupe = StringField('Nom du groupe', validators=[DataRequired()])
    style = QuerySelectField('Style musical',
                             query_factory=tousLesStyles,
                             get_label='libelle_style',
                             allow_blank=True,
                             blank_text='-- Choisir un style --')
    description = TextAreaField('Description')
    liens_photos = StringField('Lien de la photo')
    liens_reseaux_sociaux = StringField('Lien du réseau social')
    liens_videos = StringField('Lien de la vidéo')
    date_heure_arrivee = DateTimeLocalField("Date et heure d'arrivée", format='%Y-%m-%dT%H:%M', validators=[Optional()])
    date_heure_depart = DateTimeLocalField('Date et heure de départ', format='%Y-%m-%dT%H:%M', validators=[Optional()])


class FormHebergement(FlaskForm):
    """Formulaire hebergement."""
    id_hebergement = HiddenField('id_hebergement')
    nom_hebergement = StringField('Nom Hebergement :', validators=[DataRequired()])
    adresse = StringField('Adresse :', validators=[DataRequired()])
    capacite_places_par_jour = IntegerField('Capacité :', validators=[DataRequired(), NumberRange(min=1)])


class FormLogement(FlaskForm):
    """Formulaire logement."""
    id_hebergement = HiddenField('id_hebergement')
    groupe = QuerySelectField('Groupe :',
                              query_factory=tousLesGroupes,
                              get_label='nom_groupe',
                              validators=[DataRequired()])
    date_nuit = DateField('Nuit du :', validators=[DataRequired()])
    nb_places_necessaires = IntegerField('Nombre de places :', validators=[DataRequired(), NumberRange(min=1)])


class FormEvenement(FlaskForm):
    """Formulaire evenement."""
    id_evenement = HiddenField('id_evenement')
    groupe = QuerySelectField('Nom Groupe :',
                              query_factory=tousLesGroupes,
                              get_label='nom_groupe',
                              allow_blank=True,
                              blank_text='-- Choisir un groupe --')
    titre = StringField('Titre :', validators=[DataRequired()])
    type_evenement = StringField('Type :', validators=[DataRequired()])
    date_heure_debut = DateTimeLocalField('Heure de commencement :',
                                          format='%Y-%m-%dT%H:%M',
                                          validators=[DataRequired()])
    duree = IntegerField('Durée (min) :', default=60, validators=[DataRequired(), NumberRange(min=1)])
    lieu = QuerySelectField('Lieu :', query_factory=tousLesLieux, get_label='nom_lieu', validators=[DataRequired()])
    est_gratuit = SelectField('Gratuit :', choices=[('0', 'NON'), ('1', 'OUI')], default='0')
    est_public = SelectField('PUBLIC :', choices=[('1', 'OUI'), ('0', 'NON')], default='1')
    temps_montage = IntegerField('Temps montage :', validators=[Optional(), NumberRange(min=0)])
    temps_demontage = IntegerField('Temps Démontage :', validators=[Optional(), NumberRange(min=0)])
