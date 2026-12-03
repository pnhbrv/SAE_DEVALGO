# fixtures pytest : demandées en paramètre pour préparer la base
# pylint: disable=unused-argument
"""Tests : route artistes."""
from monApp.app import db
from monApp.models import Groupe


def ajouterGroupes(testapp):
    """Ajoute deux groupes à la base de test."""
    with testapp.app_context():
        db.session.add(Groupe(nom_groupe="Angèle"))
        db.session.add(Groupe(nom_groupe="Adele"))
        db.session.commit()


def testArtistesSansRecherche(client, testapp):
    """Vérifie la liste complète."""
    ajouterGroupes(testapp)
    response = client.get('/artistes/')
    assert response.status_code == 200
    assert "Angèle".encode() in response.data
    assert b"Adele" in response.data
    assert b"liste-artistes" in response.data


def testArtistesRechercheVide(client, testapp):
    """Vérifie qu'une recherche vide montre tout."""
    ajouterGroupes(testapp)
    response = client.get('/artistes/?recherche=')
    assert "Angèle".encode() in response.data
    assert b"Adele" in response.data


def testArtistesRecherche(client, testapp):
    """Vérifie la recherche par nom."""
    ajouterGroupes(testapp)
    response = client.get('/artistes/?recherche=ang')
    assert "Angèle".encode() in response.data
    assert b"Adele" not in response.data


def testArtistesAucun(client, testapp):
    """Vérifie le message sans résultat."""
    response = client.get('/artistes/?recherche=zzz')
    assert "Aucun artiste trouvé".encode() in response.data


def ajouterDonneesFiltres(testapp):
    """Ajoute les données utilisées par les filtres."""
    from datetime import date, datetime, time
    from monApp.models import AvoirStyle, Evenement, Journee, Lieu, Participer, StyleMusical
    with testapp.app_context():
        db.session.add_all([
            StyleMusical("Rock"),
            StyleMusical("Metal", 1),
            StyleMusical("Pop"),
            Groupe(nom_groupe="Gojira"),
            Groupe(nom_groupe="Angèle"),
            Journee(date(2026, 10, 10), time(14), time(4)),
            Journee(date(2026, 10, 11), time(14), time(4)),
            Lieu("CO'Met", "Orléans", 100),
            Lieu("Zénith", "Orléans", 100)
        ])
        db.session.commit()
        db.session.add_all([
            AvoirStyle(id_groupe=1, id_style=2),
            AvoirStyle(id_groupe=2, id_style=3),
            Evenement("Concert Gojira",
                      "Concert",
                      datetime(2026, 10, 10, 20),
                      60,
                      est_gratuit=True,
                      date_jour=date(2026, 10, 10),
                      id_lieu=1),
            Evenement("Concert Angèle",
                      "Concert",
                      datetime(2026, 10, 11, 20),
                      60,
                      est_gratuit=False,
                      date_jour=date(2026, 10, 11),
                      id_lieu=2)
        ])
        db.session.commit()
        db.session.add_all([Participer(id_groupe=1, id_evenement=1), Participer(id_groupe=2, id_evenement=2)])
        db.session.commit()


def testArtistesFiltresAffiches(client, testapp):
    """Vérifie l'affichage des filtres."""
    ajouterDonneesFiltres(testapp)
    response = client.get('/artistes/')
    for texte in ["Filtres", "Style", "Prix", "Date", "Lieu", "Rock", "Gratuit", "10/10/2026", "Zénith"]:
        assert texte.encode() in response.data
    assert b"style=2" in response.data


def testArtistesFiltreStyleSousGenres(client, testapp):
    """Vérifie que le filtre de style inclut les sous-genres."""
    ajouterDonneesFiltres(testapp)
    response = client.get('/artistes/?style=1')
    assert b"Gojira" in response.data
    assert "Angèle".encode() not in response.data


def testArtistesFiltresPrixDateLieu(client, testapp):
    """Vérifie les filtres de prix, date et lieu."""
    ajouterDonneesFiltres(testapp)
    response = client.get('/artistes/?prix=gratuit')
    assert b"Gojira" in response.data and "Angèle".encode() not in response.data
    response = client.get('/artistes/?date=2026-10-11')
    assert "Angèle".encode() in response.data and b"Gojira" not in response.data
    response = client.get('/artistes/?lieu=1')
    assert b"Gojira" in response.data and "Angèle".encode() not in response.data


def testArtistesFiltreInvalide(client, testapp):
    """Vérifie qu'un filtre invalide ne fait pas planter la page."""
    response = client.get('/artistes/?date=nimporte&lieu=abc')
    assert response.status_code == 200


def testArtistesPlusieursFiltres(client, testapp):
    """Vérifie la combinaison de filtres."""
    ajouterDonneesFiltres(testapp)
    response = client.get('/artistes/?style=1&prix=gratuit')
    assert b"Gojira" in response.data and "Angèle".encode() not in response.data
    response = client.get('/artistes/?style=1&prix=payant')
    assert "Aucun artiste trouvé".encode() in response.data


def testArtistesLiensGardentLesFiltres(client, testapp):
    """Vérifie que les liens conservent les filtres."""
    ajouterDonneesFiltres(testapp)
    response = client.get('/artistes/?style=1')
    assert b'href="/artistes/?style=1&amp;prix=gratuit"' in response.data
