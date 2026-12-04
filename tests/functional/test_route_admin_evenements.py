"""Tests : route admin evenements."""
from datetime import datetime, time
from monApp.app import db
from monApp.models import Evenement, Journee, Lieu, Participer
from tests.functional import login
from tests.functional.test_route_admin_groupes import remplirBase


def ajouterLieu(testapp):
    """Ajoute un lieu à la base de test."""
    with testapp.app_context():
        unLieu = Lieu(nom_lieu="Zénith", adresse="Orléans", jauge_max=5000)
        unLieu.setIdLieu(1)
        db.session.add(unLieu)
        db.session.commit()


def testEvenementAdminBeforeLogin(client):
    """Vérifie que les pages exigent une connexion."""
    response = client.get('/admin/evenement/')
    assert response.status_code == 302
    assert "/connexion/?next=%2Fadmin%2Fevenement%2F" in response.headers["Location"]
    assert client.get('/admin/evenements/').status_code == 302


def testEvenementAdminInterditAUnSpectateur(client, testapp):
    """Vérifie que les pages sont interdites à un spectateur."""
    remplirBase(testapp)
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/evenements/').status_code == 403
    assert client.get('/admin/evenement/').status_code == 403
    assert client.post('/admin/evenement/insert/', data={}).status_code == 403
    assert client.get('/admin/evenements/1/delete/').status_code == 403
    assert client.post('/admin/evenement/erase/', data={"id_evenement": "1"}).status_code == 403
    assert client.get('/admin/evenements/1/update/').status_code == 403
    assert client.post('/admin/evenement/save/', data={"id_evenement": "1"}).status_code == 403


def ajouterEvenement(testapp):
    """Ajoute un lieu, une journée et un événement."""
    ajouterLieu(testapp)
    with testapp.app_context():
        jour = datetime(2026, 10, 14).date()
        db.session.add(Journee(date_jour=jour, heure_debut_officielle=time(14, 0), heure_fin_officielle=time(4, 0)))
        unEvenement = Evenement(titre="Show Rock",
                                type_evenement="Concert",
                                date_heure_debut=datetime(2026, 10, 14, 21, 0),
                                duree=60,
                                temps_montage=30,
                                est_gratuit=True,
                                est_public=True,
                                date_jour=jour,
                                id_lieu=1)
        unEvenement.setIdEvenement(1)
        db.session.add(unEvenement)
        db.session.add(Participer(id_groupe=1, id_evenement=1))
        db.session.commit()


def testUpdateEvenementAfterLogin(client, testapp):
    """Vérifie le formulaire de modification."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/evenements/')
    assert b'href="/admin/evenements/1/update/"' in response.data
    response = client.get('/admin/evenements/1/update/')
    assert response.status_code == 200
    assert "Modification de l".encode() in response.data
    # le formulaire est pré-rempli et les groupes actuels sont affichés
    assert b'value="Show Rock"' in response.data
    assert b'value="2026-10-14T21:00"' in response.data
    assert b"Groupes actuels" in response.data
    assert b"Muse" in response.data
    assert client.get('/admin/evenements/999/update/').status_code == 404


def testCreateEvenementAfterLogin(client, testapp):
    """Vérifie le formulaire d'ajout."""
    remplirBase(testapp)
    ajouterLieu(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/evenement/')
    assert response.status_code == 200
    assert "Ajouter un événement".encode() in response.data
    assert b'name="groupe"' in response.data
    assert b'name="titre"' in response.data
    assert b'name="type_evenement"' in response.data
    assert b'name="date_heure_debut"' in response.data
    assert b'name="est_gratuit"' in response.data
    assert b'name="est_public"' in response.data
    assert b'name="temps_montage"' in response.data
    assert b'name="temps_demontage"' in response.data
    assert b"Muse" in response.data


def testInsertEvenementSuccess(client, testapp):
    """Vérifie l'ajout d'un événement."""
    remplirBase(testapp)
    ajouterLieu(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post(
        '/admin/evenement/insert/',
        data={
            "groupe": "1",
            "titre": "Concert d'ouverture",
            "type_evenement": "Concert",
            "date_heure_debut": "2026-10-14T20:30",
            "duree": "90",
            "lieu": "1",
            "est_gratuit": "1",
            "est_public": "1",
            "temps_montage": "30",
            "temps_demontage": "20",
        },
        follow_redirects=True,
    )
    assert response.request.path == "/admin/evenements/"
    assert "L'événement Concert d'ouverture a été ajouté.".encode() in response.data or \
           b"Concert d&#39;ouverture" in response.data

    with testapp.app_context():
        ev = Evenement.query.filter_by(titre="Concert d'ouverture").first()
        assert ev is not None
        assert ev.type_evenement == "Concert"
        assert ev.date_heure_debut == datetime(2026, 10, 14, 20, 30)
        assert ev.duree == 90
        assert ev.temps_montage == 30
        assert ev.temps_demontage == 20
        assert ev.est_gratuit is True
        assert ev.est_public is True
        assert db.session.get(Journee, ev.date_jour) is not None
        assert Participer.query.filter_by(id_groupe=1, id_evenement=ev.id_evenement).first() is not None


def testInsertEvenementSansTitreEchoue(client, testapp):
    """Vérifie le refus d'un événement sans titre."""
    remplirBase(testapp)
    ajouterLieu(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post(
        '/admin/evenement/insert/',
        data={"titre": ""},
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Ajouter un événement".encode() in response.data
    assert b"list-group-item-danger" in response.data
    with testapp.app_context():
        assert Evenement.query.count() == 0


def testListeEtSuppressionEvenementAfterLogin(client, testapp):
    """Vérifie la liste et la suppression d'un événement."""
    remplirBase(testapp)
    ajouterLieu(testapp)
    login(client, "admin@mail.com", "admin", "")

    response = client.get('/admin/evenements/')
    assert response.status_code == 200
    assert "Liste des événements".encode() in response.data
    assert "Aucun événement trouvé.".encode() in response.data

    client.post('/admin/evenement/insert/',
                data={
                    "groupe": "1",
                    "titre": "Show Rock",
                    "type_evenement": "Concert",
                    "date_heure_debut": "2026-10-14T21:00",
                    "duree": "60",
                    "lieu": "1",
                    "est_gratuit": "0",
                    "est_public": "1",
                })

    response = client.get('/admin/evenements/')
    assert response.status_code == 200
    assert b"Show Rock" in response.data
    assert b"Muse" in response.data
    assert b'href="/admin/evenements/1/delete/"' in response.data

    responseDel = client.get('/admin/evenements/1/delete/')
    assert responseDel.status_code == 200
    assert "Suppression de l'événement Show Rock".encode() in responseDel.data or \
           b"Show Rock" in responseDel.data
    assert client.get('/admin/evenements/999/delete/').status_code == 404

    responseErase = client.post('/admin/evenement/erase/', data={"id_evenement": "1"}, follow_redirects=True)
    assert responseErase.request.path == "/admin/evenements/"
    assert "a été supprimé.".encode() in responseErase.data
    with testapp.app_context():
        assert Evenement.query.count() == 0
        assert Participer.query.count() == 0
    assert client.post('/admin/evenement/erase/', data={"id_evenement": "999"}).status_code == 404
