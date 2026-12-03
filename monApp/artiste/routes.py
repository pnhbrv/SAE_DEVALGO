"""Routes des artistes."""
import re
from datetime import date
from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required
from . import artiste_bp
from .forms import FavoriForm
from monApp.app import db
from monApp.models import AvoirStyle, Evenement, Groupe, Journee, Lieu, MettreEnFavori, Participer, StyleMusical
from monApp.recommandation import groupesSimilaires, suggestionsGroupes


def stylesAvecSousGenres(id_style):
    """Renvoie l'id d'un style et ceux de tous ses sous-genres."""
    lesIds = [id_style]
    for unEnfant in StyleMusical.query.filter_by(id_style_parent=id_style).all():
        lesIds = lesIds + stylesAvecSousGenres(unEnfant.id_style)
    return lesIds


@artiste_bp.route('/artistes/')
def getArtistes():
    """Affiche les artistes selon la recherche et les filtres."""
    recherche = request.args.get('recherche', '').strip()
    style = request.args.get('style', type=int)
    prix = request.args.get('prix')
    jour = request.args.get('date', type=date.fromisoformat)
    lieu = request.args.get('lieu', type=int)

    requete = Groupe.query
    if recherche:
        requete = requete.filter(Groupe.nom_groupe.ilike('%' + recherche + '%'))
    if style:
        requete = requete.join(AvoirStyle, AvoirStyle.id_groupe == Groupe.id_groupe) \
                         .filter(AvoirStyle.id_style.in_(stylesAvecSousGenres(style)))
    if prix in ('gratuit', 'payant') or jour or lieu:
        requete = requete.join(Participer, Participer.id_groupe == Groupe.id_groupe) \
                         .join(Evenement, Evenement.id_evenement == Participer.id_evenement)
        if prix in ('gratuit', 'payant'):
            requete = requete.filter(Evenement.est_gratuit == (prix == 'gratuit'))
        if jour:
            requete = requete.filter(Evenement.date_jour == jour)
        if lieu:
            requete = requete.filter(Evenement.id_lieu == lieu)

    lesGroupes = requete.distinct().order_by(Groupe.nom_groupe).all()

    # suggestions de l'Algo : seulement sur la liste complète, pour un spectateur connecté
    lesSuggestions = []
    if current_user.is_authenticated and not (recherche or style or prix or jour or lieu):
        lesSuggestions = suggestionsGroupes(current_user.id_spectateur)

    return render_template('artistes_list.html',
                           title="Artistes",
                           groupes=lesGroupes,
                           suggestions=lesSuggestions,
                           styles=StyleMusical.query.order_by(StyleMusical.id_style).all(),
                           journees=Journee.query.order_by(Journee.date_jour).all(),
                           lieux=Lieu.query.order_by(Lieu.nom_lieu).all(),
                           recherche=recherche,
                           style=style,
                           prix=prix,
                           jour=jour,
                           lieu=lieu)


def lienVideoIntegree(lien):
    """Adresse à mettre dans une balise iframe pour une vidéo YouTube, ou None si le lien n'est pas une vidéo."""
    if lien is None or "watch?v=" not in lien:
        return None
    idVideo = lien.split("watch?v=")[1].split("&")[0]
    return "https://www.youtube.com/embed/" + idVideo


@artiste_bp.route('/artistes/<int:id_groupe>/')
def getArtiste(id_groupe):
    """Affiche la fiche d'un groupe."""
    unGroupe = Groupe.query.filter_by(id_groupe=id_groupe).first_or_404()

    # chaque membre avec la liste de ses instruments
    lesMembres = []
    for uneComposition in unGroupe.compositions:
        instruments = []
        for unJouer in uneComposition.membre.jouers:
            instruments.append(unJouer.instrument.libelle_instrument)
        lesMembres.append((uneComposition.membre, instruments))

    lesConcerts = Evenement.query.join(Participer, Participer.id_evenement == Evenement.id_evenement).filter(
        Participer.id_groupe == id_groupe).order_by(Evenement.date_heure_debut).all()

    estFavori = False
    if current_user.is_authenticated:
        estFavori = trouverFavori(current_user.id_spectateur, id_groupe) is not None

    return render_template('artiste_fiche.html',
                           title=unGroupe.nom_groupe,
                           groupe=unGroupe,
                           membres=lesMembres,
                           concerts=lesConcerts,
                           similaires=groupesSimilaires(unGroupe),
                           video=lienVideoIntegree(unGroupe.liens_videos),
                           est_favori=estFavori,
                           form_favori=FavoriForm())


def trouverFavori(id_spectateur, id_groupe):
    """Renvoie le favori liant ce spectateur à ce groupe, ou None."""
    return MettreEnFavori.query.filter_by(id_spectateur=id_spectateur, id_groupe=id_groupe).first()


@artiste_bp.route('/artistes/<int:id_groupe>/favori/', methods=("POST", ))
@login_required
def changerFavori(id_groupe):
    """Ajoute le groupe aux favoris du spectateur, ou l'en retire s'il y est déjà."""
    unGroupe = Groupe.query.filter_by(id_groupe=id_groupe).first_or_404()
    if FavoriForm().validate_on_submit():
        unFavori = trouverFavori(current_user.id_spectateur, id_groupe)
        if unFavori is None:
            db.session.add(MettreEnFavori(id_spectateur=current_user.id_spectateur, id_groupe=id_groupe))
            flash(unGroupe.nom_groupe + " est ajouté à vos favoris.", "succes")
        else:
            db.session.delete(unFavori)
            flash(unGroupe.nom_groupe + " est retiré de vos favoris.", "succes")
        db.session.commit()
    return redirect(url_for('artiste.getArtiste', id_groupe=id_groupe))


@artiste_bp.app_template_filter('vignette')
def vignette(url, largeur=250):
    """Version réduite d'une photo Wikimedia ; les autres adresses sont inchangées."""
    if not url or '.wikimedia.org/wikipedia/' not in url:
        return url
    url = url.split('?utm')[0]
    if '/thumb/' in url:
        return re.sub(r'/\d+px-', '/%dpx-' % largeur, url)
    # original en pleine taille : on demande à Wikimedia sa miniature
    original = re.match(r'(https://upload\.wikimedia\.org/wikipedia/\w+)/(\w/\w\w)/([^/?]+\.(?:jpe?g|png))$', url, re.I)
    if original:
        base, dossier, fichier = original.groups()
        return '%s/thumb/%s/%s/%dpx-%s' % (base, dossier, fichier, largeur, fichier)
    return url
