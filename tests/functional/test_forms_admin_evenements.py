import datetime
from monApp.app import db
from monApp.models import Evenement, Groupe, Journee, Participer
from tests.functional import login
from tests.functional.test_route_admin_evenements import ajouter_evenement
from tests.functional.test_route_admin_groupes import remplir_base


def donnees_evenement(titre, debut):
    return {"id_evenement": "1", "titre": titre, "type_evenement": "Concert", "date_heure_debut": debut,
            "duree": "90", "lieu": "1", "est_gratuit": "0", "est_public": "1", "temps_montage": "20"}


def test_save_evenement_success(client, testapp):
    remplir_base(testapp)
    ajouter_evenement(testapp)
    with testapp.app_context():
        unAutre = Groupe(nom_groupe="Indochine")
        unAutre.set_id_groupe(2)
        db.session.add(unAutre)
        db.session.commit()
    login(client, "admin@mail.com", "admin", "")
    unFormulaire = donnees_evenement("Show Indochine", "2026-10-15T22:00")
    unFormulaire["groupe"] = "2"
    response = client.post("/admin/evenement/save/", data=unFormulaire, follow_redirects=True)
    assert response.request.path == "/admin/evenements/"
    assert "Show Indochine a été modifié".encode() in response.data
    with testapp.app_context():
        unEvenement = db.session.get(Evenement, 1)
        assert unEvenement.titre == "Show Indochine"
        assert unEvenement.duree == 90
        assert unEvenement.est_gratuit is False
        # la journée suit la nouvelle date
        assert unEvenement.date_jour == datetime.date(2026, 10, 15)
        assert db.session.get(Journee, datetime.date(2026, 10, 15)) is not None
        # le nouveau groupe a remplacé l'ancien
        assert Participer.query.filter_by(id_evenement=1).count() == 1
        assert Participer.query.filter_by(id_evenement=1, id_groupe=2).first() is not None


def test_save_evenement_sans_groupe_garde_les_groupes(client, testapp):
    remplir_base(testapp)
    ajouter_evenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/evenement/save/", data=donnees_evenement("Show Rock", "2026-10-14T21:00"),
                follow_redirects=True)
    with testapp.app_context():
        assert Participer.query.filter_by(id_evenement=1, id_groupe=1).first() is not None


def test_save_evenement_apres_minuit_dans_la_journee_de_la_veille(client, testapp):
    remplir_base(testapp)
    ajouter_evenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/evenement/save/", data=donnees_evenement("Show Rock", "2026-10-15T01:00"),
                follow_redirects=True)
    with testapp.app_context():
        # un concert à 1h du matin le 15 appartient à la journée du 14
        assert db.session.get(Evenement, 1).date_jour == datetime.date(2026, 10, 14)


def test_save_evenement_sans_titre(client, testapp):
    remplir_base(testapp)
    ajouter_evenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/evenement/save/", data=donnees_evenement("", "2026-10-14T21:00"),
                           follow_redirects=True)
    assert b"list-group-item-danger" in response.data
    with testapp.app_context():
        assert db.session.get(Evenement, 1).titre == "Show Rock"


def test_save_evenement_inconnu(client, testapp):
    remplir_base(testapp)
    ajouter_evenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    unFormulaire = donnees_evenement("Show Rock", "2026-10-14T21:00")
    unFormulaire["id_evenement"] = "999"
    assert client.post("/admin/evenement/save/", data=unFormulaire).status_code == 404
