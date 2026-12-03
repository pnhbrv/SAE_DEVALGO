"""Tests : recommandation."""
import datetime
from monApp.app import db
from monApp.models import (AvoirStyle, Evenement, Groupe, Journee, Lieu, Participer, PreferenceStyle, Spectateur,
                           StyleMusical)
from monApp.recommandation import cache, concertsConseilles, preferencesDuSpectateur, suggestionsGroupes

JOUR = datetime.date(2026, 10, 10)


def ajouterStyle(id_style, libelle, idParent=None):
    """Ajoute un style à la session."""
    unStyle = StyleMusical(libelle_style=libelle, id_style_parent=idParent)
    unStyle.setIdStyle(id_style)
    db.session.add(unStyle)


def ajouterGroupe(id_groupe, nom, id_style):
    """Ajoute un groupe et son style à la session."""
    unGroupe = Groupe(nom_groupe=nom)
    unGroupe.setIdGroupe(id_groupe)
    db.session.add(unGroupe)
    db.session.add(AvoirStyle(id_groupe=id_groupe, id_style=id_style))


def ajouterConcert(id_evenement, id_groupe, heure, duree):
    """Ajoute un concert et sa participation à la session."""
    unEvenement = Evenement(titre="Concert %d" % id_evenement,
                            type_evenement="Concert",
                            date_heure_debut=datetime.datetime(2026, 10, 10, heure, 0),
                            duree=duree,
                            est_gratuit=False,
                            est_public=True,
                            date_jour=JOUR,
                            id_lieu=1)
    unEvenement.setIdEvenement(id_evenement)
    db.session.add(unEvenement)
    db.session.add(Participer(id_groupe=id_groupe, id_evenement=id_evenement))


def remplirBase(testapp):
    """Ajoute les styles, groupes et préférences de test."""
    # Rock (1) > Punk (2) ; Pop (3) ; Jazz (4)
    with testapp.app_context():
        ajouterStyle(1, "Rock")
        ajouterStyle(2, "Punk", 1)
        ajouterStyle(3, "Pop")
        ajouterStyle(4, "Jazz")
        ajouterGroupe(1, "Groupe rock", 1)
        ajouterGroupe(2, "Groupe punk", 2)
        ajouterGroupe(3, "Groupe pop", 3)
        ajouterGroupe(4, "Groupe jazz", 4)
        db.session.add(Spectateur(nom="Leroy", prenom="Emma", email="emma@mail.com", mot_de_passe="x"))
        db.session.add(
            Journee(date_jour=JOUR,
                    heure_debut_officielle=datetime.time(14, 0),
                    heure_fin_officielle=datetime.time(4, 0)))
        unLieu = Lieu(nom_lieu="Scène", adresse="Orléans", jauge_max=100)
        unLieu.setIdLieu(1)
        db.session.add(unLieu)
        db.session.commit()
        # Emma aime le rock et refuse la pop
        db.session.add(PreferenceStyle(id_spectateur=1, id_style=1, note=5))
        db.session.add(PreferenceStyle(id_spectateur=1, id_style=3, note=-2))
        db.session.commit()
    cache.invalider()


def noms(groupes):
    """Renvoie les noms des groupes."""
    resultat = []
    for unGroupe in groupes:
        resultat.append(unGroupe.nom_groupe)
    return resultat


def testPreferencesDuSpectateur(testapp):
    """Vérifie la lecture des préférences."""
    remplirBase(testapp)
    with testapp.app_context():
        assert preferencesDuSpectateur(1) == {1: 5, 3: -2}
        assert preferencesDuSpectateur(99) == {}


def testSuggestionsDuMeilleurAuMoinsBon(testapp):
    """Vérifie l'ordre des suggestions."""
    remplirBase(testapp)
    with testapp.app_context():
        # rock : 5, punk : 5 / (1+1) = 2.5 ; la pop est refusée et le jazz est neutre
        assert noms(suggestionsGroupes(1)) == ["Groupe rock", "Groupe punk"]
        assert noms(suggestionsGroupes(1, nombre=1)) == ["Groupe rock"]


def testPasDeSuggestionSansPreference(testapp):
    """Vérifie l'absence de suggestion sans préférence."""
    remplirBase(testapp)
    with testapp.app_context():
        assert suggestionsGroupes(99) == []


def testConcertsConseillesSansChevauchement(testapp):
    """Vérifie que les concerts conseillés ne se chevauchent pas."""
    remplirBase(testapp)
    with testapp.app_context():
        ajouterConcert(1, 1, 18, 60)  # rock 18h-19h
        ajouterConcert(2, 2, 18, 90)  # punk 18h-19h30 : chevauche le rock, moins bon score
        ajouterConcert(3, 3, 20, 60)  # pop : refusée
        ajouterConcert(4, 4, 21, 60)  # jazz : neutre, mais rien d'autre à cette heure
        db.session.commit()
        evenements, score = concertsConseilles(1)
        ids = []
        for unEvenement in evenements:
            ids.append(unEvenement.id_evenement)
        assert ids == [1, 4]
        assert round(score, 2) == 5.05


def testLeCacheEstUtilise(testapp):
    """Vérifie que le résultat vient du cache."""
    remplirBase(testapp)
    with testapp.app_context():
        ajouterConcert(1, 1, 18, 60)
        db.session.commit()
        concertsConseilles(1)
        # un concert ajouté sans vider le cache ne change pas le résultat déjà calculé
        ajouterConcert(2, 2, 20, 60)
        db.session.commit()
        evenements, _ = concertsConseilles(1)
        assert len(evenements) == 1
        cache.invalider(1)
        evenements, _ = concertsConseilles(1)
        assert len(evenements) == 2
