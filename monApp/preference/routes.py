"""Routes des préférences."""
from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from . import preference_bp
from .forms import PreferencesForm
from monApp.app import db
from monApp.programmation.routes import dateEnFrancais, evenementsPublics
from monApp.models import (Acheter, Evenement, Groupe, MettreEnFavori, Participer, PreferenceStyle, PreInscrire,
                           StyleMusical)
from monApp.recommandation import cache, concertsConseilles, preferencesDuSpectateur

# notes possibles : de -5 à +5, sans 0 (pas de préférence = pas de ligne dans la table)
NOTES = [5, 4, 3, 2, 1, -1, -2, -3, -4, -5]


def lireNote(valeur):
    """Renvoie la note choisie, ou None pour « pas d'avis » (ou une valeur qui n'est pas une note)."""
    for note in NOTES:
        if valeur == str(note):
            return note
    return None


def enregistrerNote(id_spectateur, id_style, note):
    """Ajoute, modifie ou retire la note d'un style."""
    unePreference = PreferenceStyle.query.filter_by(id_spectateur=id_spectateur, id_style=id_style).first()
    if note is None:
        if unePreference is not None:
            db.session.delete(unePreference)
    elif unePreference is None:
        db.session.add(PreferenceStyle(id_spectateur=id_spectateur, id_style=id_style, note=note))
    else:
        unePreference.note = note


@preference_bp.route("/mes-styles/", methods=(
    "GET",
    "POST",
))
@login_required
def mesStyles():
    """Affiche et enregistre les styles préférés."""
    unForm = PreferencesForm()
    id_spectateur = current_user.id_spectateur
    lesStyles = StyleMusical.query.order_by(StyleMusical.id_style).all()
    if unForm.validate_on_submit():
        for unStyle in lesStyles:
            note = lireNote(request.form.get("note_%d" % unStyle.id_style, ""))
            enregistrerNote(id_spectateur, unStyle.id_style, note)
        db.session.commit()
        # les recommandations déjà calculées ne correspondent plus aux nouveaux goûts
        cache.invalider(id_spectateur)
        flash("Vos styles préférés sont enregistrés.", "succes")
        return redirect(url_for("preference.mesStyles"))
    prefs = preferencesDuSpectateur(id_spectateur)
    # on déplie les parents des sous-styles déjà notés, pour que ces notes restent visibles
    parents = {unStyle.id_style: unStyle.id_style_parent for unStyle in lesStyles}
    ouverts = set()
    for id_style in prefs:
        parent = parents.get(id_style)
        while parent is not None:
            ouverts.add(parent)
            parent = parents.get(parent)
    return render_template("mes_styles.html",
                           title="Mes styles préférés",
                           form=unForm,
                           styles=lesStyles,
                           prefs=prefs,
                           notes=NOTES,
                           ouverts=ouverts)


@preference_bp.route("/mes-concerts-conseilles/")
@login_required
def mesConcertsConseilles():
    """Affiche les concerts conseillés au spectateur."""
    id_spectateur = current_user.id_spectateur
    lesEvenements, _ = concertsConseilles(id_spectateur)
    aDesPreferences = len(preferencesDuSpectateur(id_spectateur)) > 0
    return render_template("mes_concerts_conseilles.html",
                           title="Mes concerts conseillés",
                           evenements=lesEvenements,
                           a_des_preferences=aDesPreferences)


def programmeDesFavoris(id_spectateur):
    """Les événements publics des groupes favoris, rangés par journée : [[journée, [événements]], ...]."""
    lesEvenements = Evenement.query.join(Participer, Participer.id_evenement == Evenement.id_evenement) \
                                   .join(MettreEnFavori, MettreEnFavori.id_groupe == Participer.id_groupe) \
                                   .filter(MettreEnFavori.id_spectateur == id_spectateur).all()
    lesJournees = []
    #les événements sont triés par heure : une nouvelle journée commence quand date_jour change
    for unEvenement in evenementsPublics(lesEvenements):
        if len(lesJournees) == 0 or lesJournees[-1][0] != unEvenement.date_jour:
            lesJournees.append([unEvenement.date_jour, []])
        lesJournees[-1][1].append(unEvenement)
    return lesJournees


@preference_bp.route("/mon-espace/")
@login_required
def monEspace():
    """Affiche l'espace personnel du spectateur."""
    id_spectateur = current_user.id_spectateur
    lesAchats = Acheter.query.filter_by(id_spectateur=id_spectateur).order_by(Acheter.date_achat).all()
    lesConcerts = Evenement.query.join(PreInscrire, PreInscrire.id_evenement == Evenement.id_evenement).filter(
        PreInscrire.id_spectateur == id_spectateur).order_by(Evenement.date_heure_debut).all()
    lesPreferences = PreferenceStyle.query.filter_by(id_spectateur=id_spectateur).order_by(
        PreferenceStyle.note.desc()).all()
    lesFavoris = Groupe.query.join(MettreEnFavori, MettreEnFavori.id_groupe == Groupe.id_groupe).filter(
        MettreEnFavori.id_spectateur == id_spectateur).order_by(Groupe.nom_groupe).all()
    return render_template("mon_espace.html",
                           title="Mon espace",
                           achats=lesAchats,
                           concerts=lesConcerts,
                           preferences=lesPreferences,
                           favoris=lesFavoris,
                           dateEnFrancais=dateEnFrancais,
                           journees=programmeDesFavoris(id_spectateur))
