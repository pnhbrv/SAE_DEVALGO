import datetime
from monApp.app import db
from monApp.models import DateNuit, Hebergement, Journee, Loger
from tests.functional import login
from tests.functional.test_route_admin_groupes import remplir_base


def test_hebergement_admin_before_login(client):
    """Vérifie que les pages exigent une connexion."""
    assert client.get('/admin/hebergements/').status_code == 302
    response = client.get('/admin/hebergement/')
    assert response.status_code == 302
    assert "/connexion/?next=%2Fadmin%2Fhebergement%2F" in response.headers["Location"]


def test_hebergement_admin_interdit_a_un_spectateur(client, testapp):
    """Vérifie que les pages sont interdites à un spectateur."""
    remplir_base(testapp)
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/hebergements/').status_code == 403
    assert client.get('/admin/hebergement/').status_code == 403
    assert client.post('/admin/hebergement/insert/', data={}).status_code == 403
    assert client.get('/admin/hebergements/1/delete/').status_code == 403
    assert client.post('/admin/hebergement/erase/', data={"id_hebergement": "1"}).status_code == 403
    assert client.get('/admin/hebergements/1/logement/').status_code == 403
    assert client.post('/admin/logement/insert/', data={"id_hebergement": "1"}).status_code == 403


def ajouter_hebergement(testapp):
    """Ajoute un hébergement, des nuits et un logement."""
    with testapp.app_context():
        unHebergement = Hebergement("Camping Loire", "Quai du Roi", 10)
        unHebergement.set_id_hebergement(1)
        db.session.add(unHebergement)
        db.session.add(DateNuit(date_nuit=datetime.date(2026, 10, 10)))
        db.session.commit()
        db.session.add(
            Loger(id_groupe=1, id_hebergement=1, date_nuit=datetime.date(2026, 10, 10), nb_places_necessaires=4))
        db.session.commit()


def test_create_logement_after_login(client, testapp):
    """Vérifie le formulaire d'attribution d'un logement."""
    remplir_base(testapp)
    ajouter_hebergement(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/hebergements/')
    # la liste montre les groupes logés et le bouton pour en attribuer un
    assert "Nuit du 10/10 : Muse (4 places)".encode() in response.data
    assert b'href="/admin/hebergements/1/logement/"' in response.data
    response = client.get('/admin/hebergements/1/logement/')
    assert response.status_code == 200
    assert "Attribuer l'hébergement Camping Loire".encode() in response.data or \
           "Attribuer l&#39;hébergement Camping Loire".encode() in response.data
    assert b'name="groupe"' in response.data
    assert b'name="date_nuit"' in response.data
    assert b'name="nb_places_necessaires"' in response.data
    # le remplissage de chaque nuit est affiché
    assert b"10/10/2026" in response.data
    assert b"4 / 10" in response.data
    assert client.get('/admin/hebergements/999/logement/').status_code == 404


def test_create_hebergement_after_login(client, testapp):
    """Vérifie le formulaire d'ajout."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/hebergement/')
    assert response.status_code == 200
    assert "Ajouter un hébergement".encode() in response.data
    assert b'name="nom_hebergement"' in response.data
    assert b'name="adresse"' in response.data
    assert b'name="capacite_places_par_jour"' in response.data


def test_insert_hebergement_success(client, testapp):
    """Vérifie l'ajout d'un hébergement."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post(
        '/admin/hebergement/insert/',
        data={
            "nom_hebergement": "Hôtel du Loiret",
            "adresse": "12 rue Royale, Orléans",
            "capacite_places_par_jour": "40",
        },
        follow_redirects=True,
    )
    assert response.request.path == "/admin/hebergements/"
    assert "Hôtel du Loiret".encode() in response.data

    with testapp.app_context():
        h = Hebergement.query.filter_by(nom_hebergement="Hôtel du Loiret").first()
        assert h is not None
        assert h.adresse == "12 rue Royale, Orléans"
        assert h.capacite_places_par_jour == 40


def test_insert_hebergement_champs_invalides(client, testapp):
    """Vérifie le refus de champs invalides."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post(
        '/admin/hebergement/insert/',
        data={
            "nom_hebergement": "",
            "adresse": "",
            "capacite_places_par_jour": "0"
        },
        follow_redirects=True,
    )
    assert response.status_code == 200
    assert "Ajouter un hébergement".encode() in response.data
    assert b"list-group-item-danger" in response.data
    with testapp.app_context():
        assert Hebergement.query.count() == 0


def test_liste_et_suppression_hebergement_after_login(client, testapp):
    """Vérifie la liste et la suppression d'un hébergement."""
    remplir_base(testapp)
    with testapp.app_context():
        jour = datetime.date(2026, 10, 10)
        db.session.add(Journee(jour, datetime.time(14), datetime.time(4)))
        h = Hebergement("Camping Loire", "Quai du Roi", 120)
        h.set_id_hebergement(1)
        db.session.add(h)
        db.session.commit()
        db.session.add(Loger(id_groupe=1, id_hebergement=1, date_nuit=jour, nb_places_necessaires=4))
        db.session.commit()

    login(client, "admin@mail.com", "admin", "")

    response = client.get('/admin/hebergements/')
    assert response.status_code == 200
    assert "Liste des hébergements".encode() in response.data
    assert b"Camping Loire" in response.data
    assert b'href="/admin/hebergements/1/delete/"' in response.data

    response_del = client.get('/admin/hebergements/1/delete/')
    assert response_del.status_code == 200
    assert "Supprimer un hébergement".encode() in response_del.data
    assert b"Camping Loire" in response_del.data
    assert client.get('/admin/hebergements/999/delete/').status_code == 404

    response_erase = client.post('/admin/hebergement/erase/', data={"id_hebergement": "1"}, follow_redirects=True)
    assert response_erase.request.path == "/admin/hebergements/"
    assert "a été supprimé.".encode() in response_erase.data
    assert "Aucun hébergement trouvé.".encode() in response_erase.data
    with testapp.app_context():
        assert Hebergement.query.count() == 0
        assert Loger.query.count() == 0
    assert client.post('/admin/hebergement/erase/', data={"id_hebergement": "999"}).status_code == 404
