from datetime import datetime
from monApp.app import db
from monApp.models import Evenement, Journee, Lieu, Participer
from tests.functional import login
from tests.functional.test_route_admin_groupes import remplir_base


def ajouter_lieu(testapp):
    with testapp.app_context():
        unLieu = Lieu(nom_lieu="Zénith", adresse="Orléans", jauge_max=5000)
        unLieu.set_id_lieu(1)
        db.session.add(unLieu)
        db.session.commit()


def test_evenement_admin_before_login(client):
    response = client.get('/admin/evenement/')
    assert response.status_code == 302
    assert "/connexion/?next=%2Fadmin%2Fevenement%2F" in response.headers["Location"]


def test_evenement_admin_interdit_a_un_spectateur(client, testapp):
    remplir_base(testapp)
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/evenement/').status_code == 403
    assert client.post('/admin/evenement/insert/', data={}).status_code == 403


def test_create_evenement_after_login(client, testapp):
    remplir_base(testapp)
    ajouter_lieu(testapp)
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


def test_insert_evenement_success(client, testapp):
    remplir_base(testapp)
    ajouter_lieu(testapp)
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
    assert response.request.path == "/admin/"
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


def test_insert_evenement_sans_titre_echoue(client, testapp):
    remplir_base(testapp)
    ajouter_lieu(testapp)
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
