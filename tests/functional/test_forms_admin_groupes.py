import datetime
from monApp.app import db
from monApp.models import (AvoirStyle, Composer, EstSimilaire, Evenement, Groupe, Journee, Lieu, Membre, MettreEnFavori,
                           Participer, StyleMusical)
from monApp.recommandation import cache
from tests.functional import login
from tests.functional.test_forms_admin_evenements import remplir_cache
from tests.functional.test_route_admin_groupes import remplir_base


def test_insert_groupe_success(client, testapp):
    """Vérifie l'ajout d'un groupe."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/groupe/insert/",
                           data={
                               "nom_groupe": "Indochine",
                               "style": "1",
                               "description": "Groupe de rock",
                               "date_heure_arrivee": "2026-10-10T10:00",
                               "date_heure_depart": "2026-10-11T12:00"
                           },
                           follow_redirects=True)
    # redirection vers la liste avec un message
    assert response.request.path == "/admin/groupes/"
    assert "Le groupe Indochine a été ajouté".encode() in response.data
    # vérifier la base
    with testapp.app_context():
        unGroupe = Groupe.query.filter_by(nom_groupe="Indochine").first()
        assert unGroupe.description == "Groupe de rock"
        assert unGroupe.date_heure_arrivee == datetime.datetime(2026, 10, 10, 10, 0)
        assert AvoirStyle.query.filter_by(id_groupe=unGroupe.id_groupe, id_style=1).first() is not None


def test_insert_groupe_sans_nom(client, testapp):
    """Vérifie le refus d'un groupe sans nom."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/groupe/insert/", data={"nom_groupe": ""}, follow_redirects=True)
    # le formulaire est réaffiché avec l'erreur
    assert b"Ajouter un groupe" in response.data
    assert b"list-group-item-danger" in response.data
    with testapp.app_context():
        assert Groupe.query.count() == 1


def test_insert_groupe_depart_avant_arrivee(client, testapp):
    """Vérifie le refus d'un départ avant l'arrivée à l'ajout."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/groupe/insert/",
                           data={
                               "nom_groupe": "Indochine",
                               "date_heure_arrivee": "2026-10-11T10:00",
                               "date_heure_depart": "2026-10-10T10:00"
                           },
                           follow_redirects=True)
    assert "Le départ doit être après".encode() in response.data
    with testapp.app_context():
        assert Groupe.query.filter_by(nom_groupe="Indochine").first() is None


def test_save_groupe_success(client, testapp):
    """Vérifie la modification d'un groupe."""
    remplir_base(testapp)
    with testapp.app_context():
        unStyle = StyleMusical(libelle_style="Pop")
        unStyle.set_id_style(2)
        db.session.add(unStyle)
        db.session.commit()
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/groupe/save/",
                           data={
                               "id_groupe": "1",
                               "nom_groupe": "Muse (UK)",
                               "style": "2",
                               "description": "Groupe anglais"
                           },
                           follow_redirects=True)
    assert response.request.path == "/admin/groupes/"
    assert "Le groupe Muse (UK) a été modifié".encode() in response.data
    with testapp.app_context():
        unGroupe = db.session.get(Groupe, 1)
        assert unGroupe.nom_groupe == "Muse (UK)"
        assert unGroupe.description == "Groupe anglais"
        # le nouveau style a remplacé l'ancien
        assert AvoirStyle.query.filter_by(id_groupe=1).count() == 1
        assert AvoirStyle.query.filter_by(id_groupe=1, id_style=2).first() is not None


def test_save_groupe_sans_style_garde_les_styles(client, testapp):
    """Vérifie que les styles sont conservés sans choix."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/groupe/save/", data={"id_groupe": "1", "nom_groupe": "Muse"}, follow_redirects=True)
    with testapp.app_context():
        assert AvoirStyle.query.filter_by(id_groupe=1, id_style=1).first() is not None


def test_save_groupe_sans_nom(client, testapp):
    """Vérifie le refus d'une modification sans nom."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/groupe/save/", data={"id_groupe": "1", "nom_groupe": ""}, follow_redirects=True)
    # le formulaire est réaffiché avec l'erreur, et le nom n'a pas changé
    assert "Modification du groupe Muse".encode() in response.data
    assert b"list-group-item-danger" in response.data
    with testapp.app_context():
        assert db.session.get(Groupe, 1).nom_groupe == "Muse"


def test_save_groupe_depart_avant_arrivee(client, testapp):
    """Vérifie le refus d'un départ avant l'arrivée à la modification."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/groupe/save/",
                           data={
                               "id_groupe": "1",
                               "nom_groupe": "Muse",
                               "date_heure_arrivee": "2026-10-11T10:00",
                               "date_heure_depart": "2026-10-10T10:00"
                           },
                           follow_redirects=True)
    assert "Le départ doit être après".encode() in response.data
    with testapp.app_context():
        assert db.session.get(Groupe, 1).date_heure_arrivee is None


def test_save_interdit_a_un_spectateur(client, testapp):
    """Vérifie qu'un spectateur ne peut pas modifier un groupe."""
    remplir_base(testapp)
    login(client, "emma@mail.com", "emma", "")
    response = client.post("/admin/groupe/save/", data={"id_groupe": "1", "nom_groupe": "Pirate"})
    assert response.status_code == 403
    with testapp.app_context():
        assert db.session.get(Groupe, 1).nom_groupe == "Muse"


def test_erase_groupe_success(client, testapp):
    """Vérifie la suppression d'un groupe."""
    remplir_base(testapp)
    with testapp.app_context():
        # Muse joue à un concert, a un membre, un fan et un groupe similaire
        unAutre = Groupe(nom_groupe="Indochine")
        unAutre.set_id_groupe(2)
        unMembre = Membre(nom="Bellamy", prenom="Matt")
        unMembre.set_id_membre(1)
        jour = datetime.date(2026, 10, 10)
        unLieu = Lieu(nom_lieu="Zénith", adresse="Orléans", jauge_max=100)
        unLieu.set_id_lieu(1)
        db.session.add_all([
            unAutre, unMembre, unLieu,
            Journee(date_jour=jour,
                    heure_debut_officielle=datetime.time(14, 0),
                    heure_fin_officielle=datetime.time(4, 0))
        ])
        unEvenement = Evenement(titre="Concert Muse",
                                type_evenement="Concert",
                                date_heure_debut=datetime.datetime(2026, 10, 10, 21, 0),
                                duree=90,
                                est_gratuit=False,
                                est_public=True,
                                date_jour=jour,
                                id_lieu=1)
        unEvenement.set_id_evenement(1)
        db.session.add(unEvenement)
        db.session.add_all([
            Participer(id_groupe=1, id_evenement=1),
            Composer(id_membre=1, id_groupe=1),
            MettreEnFavori(id_spectateur=1, id_groupe=1),
            EstSimilaire(id_groupe=2, id_groupe_similaire=1)
        ])
        db.session.commit()

    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/groupe/erase/", data={"id_groupe": "1"}, follow_redirects=True)
    assert response.request.path == "/admin/groupes/"
    assert "Le groupe Muse a été supprimé".encode() in response.data
    with testapp.app_context():
        assert db.session.get(Groupe, 1) is None
        assert AvoirStyle.query.count() == 0
        assert Participer.query.count() == 0
        assert Composer.query.count() == 0
        assert MettreEnFavori.query.count() == 0
        assert EstSimilaire.query.count() == 0
        # l'événement et l'autre groupe sont conservés
        assert db.session.get(Evenement, 1) is not None
        assert db.session.get(Groupe, 2) is not None


def test_erase_interdit_a_un_spectateur(client, testapp):
    """Vérifie qu'un spectateur ne peut pas supprimer un groupe."""
    remplir_base(testapp)
    login(client, "emma@mail.com", "emma", "")
    response = client.post("/admin/groupe/erase/", data={"id_groupe": "1"})
    assert response.status_code == 403
    with testapp.app_context():
        assert db.session.get(Groupe, 1) is not None


def test_save_groupe_vide_le_cache(client, testapp):
    """Vérifie que la modification vide le cache."""
    remplir_base(testapp)
    remplir_cache(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/groupe/save/", data={"id_groupe": "1", "nom_groupe": "Muse"}, follow_redirects=True)
    assert cache.obtenir(1) is None


def test_erase_groupe_vide_le_cache(client, testapp):
    """Vérifie que la suppression vide le cache."""
    remplir_base(testapp)
    remplir_cache(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/groupe/erase/", data={"id_groupe": "1"}, follow_redirects=True)
    assert cache.obtenir(1) is None
