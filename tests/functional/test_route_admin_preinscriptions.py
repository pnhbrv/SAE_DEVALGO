"""Tests : route admin preinscriptions."""
from datetime import date, datetime, time
from monApp.app import db
from monApp.models import Evenement, Journee, Lieu, PreInscrire
from tests.functional import login
from tests.functional.test_route_admin_groupes import remplirBase


def testPreinscriptionsAdminBeforeLogin(client):
    """Vérifie que la liste exige une connexion."""
    response = client.get('/admin/preinscriptions/')
    assert response.status_code == 302
    assert "/connexion/?next=%2Fadmin%2Fpreinscriptions%2F" in response.headers["Location"]


def testPreinscriptionsAdminInterditAUnSpectateur(client, testapp):
    """Vérifie que la liste est interdite à un spectateur."""
    remplirBase(testapp)
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/preinscriptions/').status_code == 403


def testListePreinscriptionsVide(client, testapp):
    """Vérifie la liste sans pré-inscription."""
    remplirBase(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/preinscriptions/')
    assert response.status_code == 200
    assert "Liste des pré-inscrits".encode() in response.data
    assert "Aucun pré-inscrit trouvé.".encode() in response.data


def testListePreinscriptionsAfterLogin(client, testapp):
    """Vérifie la liste remplie."""
    remplirBase(testapp)
    with testapp.app_context():
        jour = date(2026, 10, 14)
        db.session.add(Journee(jour, time(14, 0), time(4, 0)))
        lieu = Lieu(nom_lieu="Zénith", adresse="Orléans", jauge_max=500)
        lieu.setIdLieu(1)
        db.session.add(lieu)
        db.session.commit()

        ev = Evenement(
            titre="Concert d'ouverture",
            type_evenement="Concert",
            date_heure_debut=datetime(2026, 10, 14, 20, 30),
            duree=90,
            est_gratuit=True,
            est_public=True,
            date_jour=jour,
            id_lieu=1,
        )
        ev.setIdEvenement(1)
        db.session.add(ev)
        db.session.commit()

        db.session.add(PreInscrire(id_spectateur=1, id_evenement=1))
        db.session.commit()

    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/preinscriptions/')
    assert response.status_code == 200
    assert "Liste des pré-inscrits".encode() in response.data
    assert b"Nombre de pr\xc3\xa9-inscriptions : 1" in response.data
    assert b"Concert d&#39;ouverture" in response.data or "Concert d'ouverture".encode() in response.data
    assert "Zénith".encode() in response.data
    assert b"Emma Leroy" in response.data
    assert b"emma@mail.com" in response.data
