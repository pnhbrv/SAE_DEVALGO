"""Tests : route menu."""


def testIndex(client):
    """Vérifie la page d'accueil."""
    response = client.get('/')
    assert response.status_code == 200
    assert "Le Festival phare d'Orléans".encode() in response.data
    assert b"navbar-festiuto" not in response.data
    assert b'href="/compte/"' in response.data


def testIndexConnecte(client, testapp):
    """Vérifie l'accueil d'un spectateur connecté."""
    from monApp.app import db
    from monApp.commands import hacher
    from monApp.models import Spectateur
    from tests.functional import login
    with testapp.app_context():
        db.session.add(Spectateur(nom="Leroy", prenom="Emma", email="emma@mail.com", mot_de_passe=hacher("emma")))
        db.session.commit()
    response = login(client, "emma@mail.com", "emma", "/index/")
    assert response.request.path == "/index/"
    assert b"navbar-festiuto" in response.data
    assert "Réservez Maintenant".encode() not in response.data


def testIndexSlash(client):
    """Vérifie l'adresse /index/."""
    response = client.get('/index/')
    assert response.status_code == 200


def testIndexLienArtistes(client, testapp):
    """Vérifie le lien vers les artistes."""
    from monApp.app import db
    from monApp.commands import hacher
    from monApp.models import Spectateur
    from tests.functional import login
    with testapp.app_context():
        db.session.add(Spectateur(nom="Leroy", prenom="Emma", email="emma@mail.com", mot_de_passe=hacher("emma")))
        db.session.commit()
    response = login(client, "emma@mail.com", "emma", "/index/")
    assert b'href="/artistes/">Artiste</a>' in response.data
    response = client.get('/artistes/')
    assert response.status_code == 200
    assert b"liste-artistes" in response.data


def testIndexTetesDAffiche(client, testapp):
    """Vérifie que seules les têtes d'affiche sont présentées, avec leur description."""
    from monApp.app import db
    from monApp.models import Groupe
    assert "Têtes d'affiche".encode() not in client.get('/').data
    with testapp.app_context():
        db.session.add(Groupe(nom_groupe="Stromae", description="Auteur-compositeur belge."))
        db.session.add(Groupe(nom_groupe="Groupe inconnu"))
        db.session.commit()
    html = client.get('/').data.decode()
    assert "Stromae" in html and "Auteur-compositeur belge." in html
    assert "Groupe inconnu" not in html
