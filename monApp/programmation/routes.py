# Programmation du festival par jour, lieu, artiste ou style
# [Source : Festival.pdf §1 ; maquette « Programmation » ; TP 3 — request.args ; TP 2 — filter_by, get]
"""Routes de la programmation."""
import datetime
from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from . import programmation_bp
from monApp.app import db
from monApp.models import (Acheter, AvoirStyle, DonnerAcces, Evenement, Groupe, JOURS_PAR_PASS, Journee, Lieu,
                           PreInscrire, Spectateur, StyleMusical)
from monApp.artiste.routes import stylesAvecSousGenres
from monApp.programmation.forms import FormInscription

JOURS = ["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche"]
MOIS = [
    "Janvier", "Février", "Mars", "Avril", "Mai", "Juin", "Juillet", "Août", "Septembre", "Octobre", "Novembre",
    "Décembre"
]


def dateEnFrancais(uneDate):
    """Renvoie la date écrite en français."""
    # ex. « Mardi 13 Octobre » comme sur la maquette
    return JOURS[uneDate.weekday()] + " " + str(uneDate.day) + " " + MOIS[uneDate.month - 1]


def evenementsPublics(lesEvenements):
    """Renvoie les événements publics, sans doublon et triés par heure."""
    # seuls les événements publics apparaissent dans la programmation [Source : Festival.pdf §2 ; EVENEMENT.est_public]
    lesPublics = []
    for unEvenement in lesEvenements:
        if unEvenement.est_public and unEvenement not in lesPublics:
            lesPublics.append(unEvenement)
    return sorted(lesPublics, key=lambda e: e.date_heure_debut)


@programmation_bp.route('/programmation/')
def getProgrammation():
    """Affiche la programmation par jour, lieu, artiste ou style."""
    vue = request.args.get('vue', 'jour')
    choix = request.args.get('choix')
    lesEvenements = []
    options = []

    if vue == 'lieu':
        for unLieu in Lieu.query.all():
            options.append((str(unLieu.id_lieu), unLieu.nom_lieu))
        if choix is None:
            choix = options[0][0]
        lesEvenements = Evenement.query.filter_by(id_lieu=int(choix)).all()
    elif vue == 'artiste':
        for unGroupe in sorted(Groupe.query.all(), key=lambda g: g.nom_groupe):
            options.append((str(unGroupe.id_groupe), unGroupe.nom_groupe))
        if choix is None:
            choix = options[0][0]
        unGroupe = db.session.get(Groupe, int(choix))
        for uneParticipation in unGroupe.participations.all():
            lesEvenements.append(uneParticipation.evenement)
    elif vue == 'style':
        for unStyle in StyleMusical.query.filter_by(id_style_parent=None).all():
            options.append((str(unStyle.id_style), unStyle.libelle_style))
        if choix is None:
            choix = options[0][0]
        for id_style in stylesAvecSousGenres(int(choix)):
            for unLien in AvoirStyle.query.filter_by(id_style=id_style).all():
                for uneParticipation in unLien.groupe.participations.all():
                    lesEvenements.append(uneParticipation.evenement)
    else:
        vue = 'jour'
        for uneJournee in Journee.query.all():
            options.append((uneJournee.date_jour.isoformat(), dateEnFrancais(uneJournee.date_jour)))
        if choix is None:
            choix = options[0][0]
        for unEvenement in Evenement.query.all():
            if unEvenement.date_jour.isoformat() == choix:
                lesEvenements.append(unEvenement)

    return render_template("programmation.html",
                           title="Programmation",
                           vue=vue,
                           choix=choix,
                           options=options,
                           evenements=evenementsPublics(lesEvenements),
                           dateEnFrancais=dateEnFrancais,
                           inscriptionForm=FormInscription())


def finEvenement(unEvenement):
    """Renvoie la date et l'heure de fin d'un événement."""
    return unEvenement.date_heure_debut + datetime.timedelta(minutes=unEvenement.duree)


def verifierPreInscription(unSpectateur, unEvenement):
    """Renvoie le motif de refus d'une pré-inscription, ou None si elle est possible."""
    # Règles des triggers BEFORE INSERT ON PRE_INSCRIRE de SQL/Creation.sql, recodées en Python
    # 1. TRG_Check_Droit_PreInscription : un billet acheté donne accès à la journée
    aDroit = False
    for unAchat in Acheter.query.filter_by(id_spectateur=unSpectateur.id_spectateur).all():
        # un billet acheté pour un jour précis ne donne accès qu'à ses jours
        # shortcut: un achat sans jour (pass festival, ancien achat) donne accès à toute la période,
        # à resserrer si on migre les anciens achats
        if unAchat.date_jour_choisi is not None:
            dernier = unAchat.date_jour_choisi + datetime.timedelta(
                days=JOURS_PAR_PASS.get(unAchat.type_billet.libelle, 1) - 1)
            if not unAchat.date_jour_choisi <= unEvenement.date_jour <= dernier:
                continue
        if DonnerAcces.query.filter_by(id_type_billet=unAchat.id_type_billet,
                                       date_jour=unEvenement.date_jour).first() is not None:
            aDroit = True
    if not aDroit:
        return "Le spectateur ne possède aucun billet donnant accès à cette journée."
    # 2. TRG_Check_PreInscription_Est_Public
    if not unEvenement.est_public:
        return "La pré-inscription est réservée aux événements publics."
    # 3. TRG_Check_Jauge_Lieu (fonction CalculerOccupationLieu : inscrits du lieu sur la journée)
    occupation = 0
    for autre in Evenement.query.filter_by(id_lieu=unEvenement.id_lieu, date_jour=unEvenement.date_jour).all():
        occupation = occupation + autre.pre_inscriptions.count()
    if occupation >= unEvenement.lieu.jauge_max:
        return "La jauge maximale du lieu est atteinte."
    # 4. TRG_Check_Ubiquite_Spectateur : pas deux inscriptions sur le même créneau
    for uneInscription in unSpectateur.pre_inscriptions.all():
        autre = uneInscription.evenement
        if autre.date_heure_debut < finEvenement(unEvenement) and finEvenement(autre) > unEvenement.date_heure_debut:
            return "Le spectateur est déjà inscrit sur ce créneau."
    return None


@programmation_bp.route('/inscription/insert/', methods=("POST", ))
@login_required
def insertInscription():
    """Enregistre la pré-inscription à un événement."""
    # [Source : TP 5 — vue POST ; TP 6 — login_required ; Festival.pdf §1 — pré-inscription]
    unForm = FormInscription()
    unEvenement = db.session.get(Evenement, int(unForm.id_evenement.data))
    if isinstance(current_user, Spectateur):
        message = verifierPreInscription(current_user, unEvenement)
        if message is not None:
            # message flash [Source : TP 3 — get_flashed_messages ; votre validation du 18/11]
            flash(message, "erreur")
        else:
            db.session.add(PreInscrire(id_spectateur=current_user.id_spectateur, id_evenement=unEvenement.id_evenement))
            db.session.commit()
    return redirect(url_for('programmation.getProgrammation', vue='jour', choix=unEvenement.date_jour.isoformat()))
