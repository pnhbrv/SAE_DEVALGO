"""Routes des événements."""
from datetime import date, timedelta
from flask import render_template, request
from flask_login import current_user
from sqlalchemy import or_
from . import evenement_bp
from monApp.artiste.routes import stylesAvecSousGenres
from monApp.models import AvoirStyle, Evenement, Groupe, Journee, Lieu, Participer, StyleMusical
from monApp.recommandation import concertsConseilles

JOURS_FR = ("Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi", "Samedi", "Dimanche")
MOIS_FR = (
    "janvier",
    "février",
    "mars",
    "avril",
    "mai",
    "juin",
    "juillet",
    "août",
    "septembre",
    "octobre",
    "novembre",
    "décembre",
)


def formaterDateFr(uneDate):
    """Formate une date en français sans dépendre de la locale du système (ex: Mercredi 14 octobre)."""
    return f"{JOURS_FR[uneDate.weekday()]} {uneDate.day} {MOIS_FR[uneDate.month - 1]}"


def photoEvenement(unEvenement):
    """Renvoie le premier lien photo trouvé parmi les groupes participants, ou None."""
    for uneParticipation in unEvenement.participations:
        if uneParticipation.groupe and uneParticipation.groupe.liens_photos:
            return uneParticipation.groupe.liens_photos
    return None


def preparerEvenement(unEvenement):
    """Prépare les données d'affichage d'un événement pour le template."""
    heureFin = unEvenement.date_heure_debut + timedelta(minutes=unEvenement.duree or 0)
    return {
        "evenement": unEvenement,
        "participations": unEvenement.participations.all(),
        "photo": photoEvenement(unEvenement),
        "heure_debut": unEvenement.date_heure_debut.strftime('%H:%M'),
        "heure_fin": heureFin.strftime('%H:%M'),
        "date_label": formaterDateFr(unEvenement.date_jour),
    }


@evenement_bp.route('/evenements/')
def getEvenements():
    """Affiche les événements publics selon la recherche et les filtres."""
    recherche = request.args.get('recherche', '').strip()
    style = request.args.get('style', type=int)
    prix = request.args.get('prix')
    jour = request.args.get('date', type=date.fromisoformat)
    lieu = request.args.get('lieu', type=int)

    requete = Evenement.query.filter(or_(Evenement.est_public.is_(True), Evenement.est_public.is_(None)))

    if recherche or style:
        requete = (requete.outerjoin(Participer, Participer.id_evenement == Evenement.id_evenement).outerjoin(
            Groupe,
            Groupe.id_groupe == Participer.id_groupe).outerjoin(AvoirStyle,
                                                                AvoirStyle.id_groupe == Groupe.id_groupe).outerjoin(
                                                                    StyleMusical,
                                                                    StyleMusical.id_style == AvoirStyle.id_style))

    if recherche:
        motif = f"%{recherche}%"
        requete = requete.filter(
            or_(
                Evenement.titre.ilike(motif),
                Evenement.type_evenement.ilike(motif),
                Groupe.nom_groupe.ilike(motif),
                StyleMusical.libelle_style.ilike(motif),
            ))

    if style:
        requete = requete.filter(AvoirStyle.id_style.in_(stylesAvecSousGenres(style)))

    if prix in ('gratuit', 'payant'):
        requete = requete.filter(Evenement.est_gratuit == (prix == 'gratuit'))
    if jour:
        requete = requete.filter(Evenement.date_jour == jour)
    if lieu:
        requete = requete.filter(Evenement.id_lieu == lieu)

    lesEvenements = requete.distinct().order_by(Evenement.date_jour, Evenement.date_heure_debut).all()

    groupesParJour = []
    indexJours = {}
    for unEvenement in lesEvenements:
        dateJ = unEvenement.date_jour
        if dateJ not in indexJours:
            bloc = {
                "date": dateJ,
                "label": formaterDateFr(dateJ),
                "evenements": [],
            }
            indexJours[dateJ] = bloc
            groupesParJour.append(bloc)

        indexJours[dateJ]["evenements"].append(preparerEvenement(unEvenement))

    # recommandations de l'Algo : aperçu limité (4 concerts) sur la liste complète pour un spectateur connecté
    evenementsConseilles = []
    if current_user.is_authenticated and not (recherche or style or prix or jour or lieu):
        conseilles, _ = concertsConseilles(current_user.id_spectateur)
        evenementsConseilles = [preparerEvenement(e) for e in conseilles if e is not None][:4]

    return render_template(
        'evenements_list.html',
        title="Événements",
        evenements=lesEvenements,
        evenements_conseilles=evenementsConseilles,
        groupes_par_jour=groupesParJour,
        styles=StyleMusical.query.order_by(StyleMusical.id_style).all(),
        journees=Journee.query.order_by(Journee.date_jour).all(),
        lieux=Lieu.query.order_by(Lieu.nom_lieu).all(),
        recherche=recherche,
        style=style,
        prix=prix,
        jour=jour,
        lieu=lieu,
    )
