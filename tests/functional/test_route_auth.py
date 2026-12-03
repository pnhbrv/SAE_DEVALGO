"""Tests : route auth."""
from monApp.app import db
from monApp.commands import hacher
from monApp.models import Spectateur
from tests.functional import login


def ajouterComptes(testapp):
    """Ajoute un spectateur de test."""
    with testapp.app_context():
        db.session.add(Spectateur(nom="Leroy", prenom="Emma", email="emma@mail.com", mot_de_passe=hacher("emma")))
        db.session.commit()


def testCompte(client):
    """Vérifie la page du compte."""
    response = client.get('/compte/')
    assert response.status_code == 200
    assert b"Se connecter" in response.data
    assert "Créer votre compte".encode() in response.data


def testLoginGet(client):
    """Vérifie le formulaire de connexion et la page suivante."""
    response = client.get('/connexion/?next=/index/')
    assert response.status_code == 200
    assert b'value="/index/"' in response.data


def testLoginSpectateur(client, testapp):
    """Vérifie la connexion d'un spectateur."""
    ajouterComptes(testapp)
    response = login(client, "emma@mail.com", "emma", "")
    assert response.status_code == 200
    assert "Déconnexion".encode() in response.data


def testLoginEchec(client, testapp):
    """Vérifie le refus de mauvais identifiants."""
    ajouterComptes(testapp)
    response = login(client, "emma@mail.com", "faux", "")
    assert response.request.path == "/connexion/"
    response = login(client, "inconnu@mail.com", "x", "")
    assert response.request.path == "/connexion/"


def testLogout(client, testapp):
    """Vérifie la déconnexion."""
    ajouterComptes(testapp)
    login(client, "emma@mail.com", "emma", "")
    response = client.get('/deconnexion/', follow_redirects=True)
    assert response.status_code == 200
    assert "Déconnexion".encode() not in response.data
    assert b'href="/compte/"' in response.data


def testInscriptionGet(client):
    """Vérifie le formulaire d'inscription."""
    response = client.get('/inscription/')
    assert response.status_code == 200
    assert b"Bienvenue" in response.data


def testInscriptionPost(client, testapp):
    """Vérifie la création d'un compte."""
    response = client.post('/inscription/',
                           data={
                               "nom": "Faure",
                               "prenom": "Louis",
                               "email": "louis@mail.com",
                               "mot_de_passe": "louis"
                           },
                           follow_redirects=True)
    assert response.request.path == "/connexion/"
    with testapp.app_context():
        unSpectateur = Spectateur.query.filter_by(email="louis@mail.com").first()
        assert unSpectateur.mot_de_passe == hacher("louis")
    response = login(client, "louis@mail.com", "louis", "")
    assert "Déconnexion".encode() in response.data


def testInscriptionEmailExistant(client, testapp):
    """Vérifie le refus d'un email déjà utilisé."""
    ajouterComptes(testapp)
    response = client.post('/inscription/',
                           data={
                               "nom": "X",
                               "prenom": "Y",
                               "email": "emma@mail.com",
                               "mot_de_passe": "z"
                           })
    assert response.status_code == 200
    assert "Ce mail est déjà utilisé.".encode() in response.data


def testInscriptionChampsVides(client):
    """Vérifie le refus de champs vides."""
    response = client.post('/inscription/', data={})
    assert response.status_code == 200
    assert b"list-group-item-danger" in response.data
