"""Lien entre le site et la partie Algo : on lit la base, puis on appelle les fonctions de Algo/."""
import os
import sys
from datetime import timedelta

# Algo/ n'est pas un paquet Python : on ajoute le dossier au chemin pour importer ses modules
DOSSIER_ALGO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Algo")
if DOSSIER_ALGO not in sys.path:
    sys.path.append(DOSSIER_ALGO)

from cache import CacheRecommandations, recommander
from genres import construireArbre
from modeles import Concert
from scoring import SCORE_NEUTRE, scoreConcert

from .models import EstSimilaire, Evenement, Groupe, PreferenceStyle, StyleMusical

# temps (en minutes) pour aller d'un lieu du festival à un autre
TEMPS_TRAJET = 15

# la programmation n'a pas de numéro de version dans la base du site : le cache d'un spectateur
# est vidé quand il change ses préférences (voir preference/routes.py), et le cache de tout le monde
# est vidé quand l'organisateur change la programmation (voir admin/routes.py)
VERSION_PROGRAMMATION = 1

cache = CacheRecommandations()


def arbreDesStyles():
    """Construit l'arbre des styles depuis la base."""
    lignes = []
    for unStyle in StyleMusical.query.all():
        lignes.append((unStyle.id_style, unStyle.libelle_style, unStyle.id_style_parent))
    return construireArbre(lignes)


def preferencesDuSpectateur(id_spectateur):
    """Renvoie {id_style: note}, le format attendu par scoring.py."""
    prefs = {}
    for unePreference in PreferenceStyle.query.filter_by(id_spectateur=id_spectateur).all():
        prefs[unePreference.id_style] = unePreference.note
    return prefs


def stylesDuGroupe(unGroupe):
    """Renvoie les ids des styles d'un groupe."""
    ids = []
    for unLien in unGroupe.styles:
        ids.append(unLien.id_style)
    return ids


def classerGroupes(prefs, nombre, idsExclus=()):
    """Les groupes du meilleur score au moins bon pour ces préférences.

    Un groupe écarté (style refusé) ou sans rapport avec les préférences (score neutre) n'est pas gardé.
    """
    if len(prefs) == 0:
        return []
    arbre = arbreDesStyles()

    resultats = []
    groupesParId = {}
    for unGroupe in Groupe.query.all():
        if unGroupe.id_groupe not in idsExclus:
            score = scoreConcert(arbre, prefs, stylesDuGroupe(unGroupe))
            if score is not None and score > SCORE_NEUTRE:
                communs = len(set(stylesDuGroupe(unGroupe)) & set(prefs))
                resultats.append((score, communs, unGroupe.id_groupe))
                groupesParId[unGroupe.id_groupe] = unGroupe

    # tri sur le score puis, à égalité, sur le nombre de styles en commun (même sous-style d'abord)
    resultats.sort(reverse=True)

    groupes = []
    for score, communs, id_groupe in resultats[:nombre]:
        groupes.append(groupesParId[id_groupe])
    return groupes


def suggestionsGroupes(id_spectateur, nombre=6):
    """Les groupes que le spectateur aimera le plus."""
    return classerGroupes(preferencesDuSpectateur(id_spectateur), nombre)


def groupesSimilaires(unGroupe, nombre=4):
    """Les groupes proches de celui-ci.

    D'abord ceux que l'organisateur a déclarés similaires (table EST_SIMILAIRE), puis on complète avec
    l'algo : on fait comme si un spectateur aimait (+5) les styles du groupe, et on garde ses meilleures
    suggestions. Un groupe d'un sous-genre voisin arrive donc avant un groupe d'un autre genre.
    """
    similaires = []
    idsDejaPris = [unGroupe.id_groupe]
    for unLien in EstSimilaire.query.filter_by(id_groupe=unGroupe.id_groupe).all():
        unSimilaire = Groupe.query.filter_by(id_groupe=unLien.id_groupe_similaire).first()
        if unSimilaire is not None and len(similaires) < nombre:
            similaires.append(unSimilaire)
            idsDejaPris.append(unSimilaire.id_groupe)

    prefs = {}
    for id_style in stylesDuGroupe(unGroupe):
        prefs[id_style] = 5
    for unProche in classerGroupes(prefs, nombre - len(similaires), idsDejaPris):
        similaires.append(unProche)
    return similaires


def concertDepuisEvenement(unEvenement):
    """Transforme un EVENEMENT de la base en Concert de Algo/modeles.py."""
    genres = []
    for uneParticipation in unEvenement.participations:
        for id_style in stylesDuGroupe(uneParticipation.groupe):
            if id_style not in genres:
                genres.append(id_style)
    # la fin ne compte pas le démontage : le spectateur peut partir dès la fin du concert
    fin = unEvenement.date_heure_debut + timedelta(minutes=unEvenement.duree)
    return Concert(unEvenement.id_evenement, unEvenement.date_heure_debut, fin, genres, lieu=unEvenement.id_lieu)


def concertsConseilles(id_spectateur):
    """Le planning conseillé : les concerts qui ne se chevauchent pas avec le meilleur score total.

    Renvoie la liste des Evenement, dans l'ordre chronologique, et le score total.
    """
    if cache.estValide(id_spectateur, VERSION_PROGRAMMATION):
        # résultat déjà calculé : on évite même de relire la programmation dans la base
        selection, scoreTotal = cache.obtenir(id_spectateur)
    else:
        prefs = preferencesDuSpectateur(id_spectateur)
        if len(prefs) == 0:
            return [], 0.0
        concerts = []
        for unEvenement in Evenement.query.filter_by(type_evenement="Concert", est_public=True).all():
            concerts.append(concertDepuisEvenement(unEvenement))
        selection, scoreTotal = recommander(id_spectateur,
                                            arbreDesStyles(),
                                            prefs,
                                            concerts,
                                            cache=cache,
                                            versionProg=VERSION_PROGRAMMATION,
                                            trajets=TEMPS_TRAJET)

    evenements = []
    for unConcert in selection:
        evenements.append(Evenement.query.filter_by(id_evenement=unConcert.id).first())
    return evenements, scoreTotal
