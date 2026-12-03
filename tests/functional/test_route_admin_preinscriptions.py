from datetime import date, datetime, time
from monApp.app import db
from monApp.models import Evenement, Journee, Lieu, PreInscrire
from tests.functional import login
from tests.functional.test_route_admin_groupes import remplir_base


def test_preinscriptions_admin_before_login(client):
    """Vérifie que la liste exige une connexion."""
    response = client.get('/admin/preinscriptions/')
    assert response.status_code == 302
    assert "/connexion/?next=%2Fadmin%2Fpreinscriptions%2F" in response.headers["Location"]


def test_preinscriptions_admin_interdit_a_un_spectateur(client, testapp):
    """Vérifie que la liste est interdite à un spectateur."""
    remplir_base(testapp)
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/preinscriptions/').status_code == 403


def test_liste_preinscriptions_vide(client, testapp):
    """Vérifie la liste sans pré-inscription."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/preinscriptions/')
    assert response.status_code == 200
    assert "Liste des pré-inscrits".encode() in response.data
    assert "Aucun pré-inscrit trouvé.".encode() in response.data


def test_liste_preinscriptions_after_login(client, testapp):
    """Vérifie la liste remplie."""
    remplir_base(testapp)
    with testapp.app_context():
        jour = date(2026, 10, 14)
        db.session.add(Journee(jour, time(14, 0), time(4, 0)))
        lieu = Lieu(nom_lieu="Zénith", adresse="Orléans", jauge_max=500)
        lieu.set_id_lieu(1)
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
        ev.set_id_evenement(1)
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
