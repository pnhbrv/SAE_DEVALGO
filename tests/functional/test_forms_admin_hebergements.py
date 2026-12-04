"""Tests : forms admin hebergements."""
import datetime
from monApp.app import db
from monApp.models import DateNuit, Groupe, Loger
from tests.functional import login
from tests.functional.test_route_admin_groupes import remplirBase
from tests.functional.test_route_admin_hebergements import ajouterHebergement


def ajouterGroupe(testapp):
    """Ajoute un second groupe à la base de test."""
    with testapp.app_context():
        unGroupe = Groupe(nom_groupe="Indochine")
        unGroupe.setIdGroupe(2)
        db.session.add(unGroupe)
        db.session.commit()


def testInsertLogementSuccess(client, testapp):
    """Vérifie l'attribution d'un logement."""
    remplirBase(testapp)
    ajouterHebergement(testapp)
    ajouterGroupe(testapp)
    login(client, "admin@mail.com", "admin", "")
    # 4 places déjà prises sur 10 la nuit du 10/10 : il en reste 6
    response = client.post("/admin/logement/insert/",
                           data={
                               "id_hebergement": "1",
                               "groupe": "2",
                               "date_nuit": "2026-10-10",
                               "nb_places_necessaires": "6"
                           },
                           follow_redirects=True)
    assert response.request.path == "/admin/hebergements/"
    assert "Le groupe Indochine est logé à Camping Loire la nuit du 10/10/2026".encode() in response.data
    with testapp.app_context():
        unLogement = db.session.get(Loger, (2, 1, datetime.date(2026, 10, 10)))
        assert unLogement.nb_places_necessaires == 6
        # la nuit a été créée pour respecter la clé étrangère
        assert db.session.get(DateNuit, datetime.date(2026, 10, 10)) is not None


def testInsertLogementCapaciteDepassee(client, testapp):
    """Vérifie le refus au-delà de la capacité."""
    remplirBase(testapp)
    ajouterHebergement(testapp)
    ajouterGroupe(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/logement/insert/",
                           data={
                               "id_hebergement": "1",
                               "groupe": "2",
                               "date_nuit": "2026-10-10",
                               "nb_places_necessaires": "7"
                           },
                           follow_redirects=True)
    assert "Il ne reste que 6 place(s) libre(s)".encode() in response.data
    with testapp.app_context():
        assert Loger.query.filter_by(id_groupe=2).count() == 0


def testInsertLogementAutreNuitCapaciteEntiere(client, testapp):
    """Vérifie que la capacité est comptée par nuit."""
    remplirBase(testapp)
    ajouterHebergement(testapp)
    ajouterGroupe(testapp)
    login(client, "admin@mail.com", "admin", "")
    # la capacité se compte par nuit : la nuit du 11/10, les 10 places sont libres
    client.post("/admin/logement/insert/",
                data={
                    "id_hebergement": "1",
                    "groupe": "2",
                    "date_nuit": "2026-10-11",
                    "nb_places_necessaires": "10"
                },
                follow_redirects=True)
    with testapp.app_context():
        assert db.session.get(Loger, (2, 1, datetime.date(2026, 10, 11))) is not None


def testInsertLogementGroupeDejaLoge(client, testapp):
    """Vérifie le refus d'un groupe déjà logé."""
    remplirBase(testapp)
    ajouterHebergement(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/logement/insert/",
                           data={
                               "id_hebergement": "1",
                               "groupe": "1",
                               "date_nuit": "2026-10-10",
                               "nb_places_necessaires": "1"
                           },
                           follow_redirects=True)
    assert "Ce groupe est déjà logé ici cette nuit-là.".encode() in response.data
    with testapp.app_context():
        assert db.session.get(Loger, (1, 1, datetime.date(2026, 10, 10))).nb_places_necessaires == 4


def testInsertLogementChampsManquants(client, testapp):
    """Vérifie le refus d'un formulaire incomplet."""
    remplirBase(testapp)
    ajouterHebergement(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/logement/insert/",
                           data={
                               "id_hebergement": "1",
                               "nb_places_necessaires": "0"
                           },
                           follow_redirects=True)
    assert b"list-group-item-danger" in response.data
    with testapp.app_context():
        assert Loger.query.count() == 1


def testInsertLogementHebergementInconnu(client, testapp):
    """Vérifie le cas d'un hébergement inconnu."""
    remplirBase(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/logement/insert/",
                           data={
                               "id_hebergement": "999",
                               "groupe": "1",
                               "date_nuit": "2026-10-10",
                               "nb_places_necessaires": "1"
                           })
    assert response.status_code == 404
