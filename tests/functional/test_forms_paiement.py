from monApp.app import db
from datetime import date, time
from monApp.models import Acheter, Journee, TypeBillet
from tests.functional.test_route_paiement import connecter_spectateur


def ajouter_types_billet(testapp):
    """Ajoute les types de billets et les journées."""
    with testapp.app_context():
        db.session.add_all([
            TypeBillet(libelle="Pass 1 jour", prix=35.00),
            TypeBillet(libelle="Pass étudiant", prix=25.00),
            TypeBillet(libelle="Pass festival", prix=79.99),
        ])
        db.session.add_all(
            [Journee(date(2026, 10, 10), time(14), time(4)),
             Journee(date(2026, 10, 11), time(14), time(4))])
        db.session.commit()


def test_confirmer_le_paiement_enregistre_les_billets(client, testapp):
    """Vérifie l'enregistrement des billets payés."""
    ajouter_types_billet(testapp)
    connecter_spectateur(client, testapp)
    client.get('/billeterie/selection/1/?jour=2026-10-10')

    # deux billets du même type et un autre : trois achats, chacun avec son jour
    response = client.post('/achat/insert/',
                           data={
                               "id_type_billet": ["1", "1", "2"],
                               "date_jour": ["2026-10-10", "2026-10-11", "2026-10-10"]
                           },
                           follow_redirects=True)

    assert response.request.path == "/mon-espace/"
    assert "Paiement confirmé".encode() in response.data
    assert "Pass étudiant (Samedi 10 Octobre)".encode() in response.data
    with testapp.app_context():
        assert Acheter.query.filter_by(id_spectateur=1).count() == 3
        assert Acheter.query.filter_by(id_spectateur=1, id_type_billet=1).count() == 2
        assert Acheter.query.filter_by(id_spectateur=1, id_type_billet=1, date_jour_choisi=date(2026, 10,
                                                                                                11)).count() == 1
    # la sélection de la billetterie est vidée après l'achat
    response = client.get('/paiement/')
    assert "Aucun billet sélectionné".encode() in response.data


def test_confirmer_sans_billet_ou_avec_un_billet_inconnu(client, testapp):
    """Vérifie le refus sans billet valide."""
    ajouter_types_billet(testapp)
    connecter_spectateur(client, testapp)

    response = client.post('/achat/insert/', data={}, follow_redirects=True)
    assert "Aucun billet sélectionné".encode() in response.data

    response = client.post('/achat/insert/', data={"id_type_billet": ["999"]}, follow_redirects=True)
    assert "ne sont plus disponibles".encode() in response.data
    with testapp.app_context():
        assert Acheter.query.count() == 0


def test_confirmer_demande_une_connexion(client, testapp):
    """Vérifie que l'achat exige une connexion."""
    ajouter_types_billet(testapp)
    response = client.post('/achat/insert/', data={"id_type_billet": ["1"]}, follow_redirects=True)
    assert response.request.path == "/connexion/"
    with testapp.app_context():
        assert Acheter.query.count() == 0


def test_confirmer_refuse_un_jour_manquant_ou_invalide(client, testapp):
    """Vérifie le refus d'un jour absent ou invalide."""
    ajouter_types_billet(testapp)
    connecter_spectateur(client, testapp)
    for donnees in ({
            "id_type_billet": ["1"]
    }, {
            "id_type_billet": ["1"],
            "date_jour": ["2030-01-01"]
    }, {
            "id_type_billet": ["1"],
            "date_jour": ["abc"]
    }, {
            "id_type_billet": ["1"],
            "date_jour": [""]
    }):
        response = client.post('/achat/insert/', data=donnees, follow_redirects=True)
        assert "Choisissez le jour de votre Pass 1 jour.".encode() in response.data
    with testapp.app_context():
        assert Acheter.query.count() == 0


def test_pass_festival_ignore_le_jour_envoye(client, testapp):
    """Vérifie que le pass festival n'a pas de jour choisi."""
    ajouter_types_billet(testapp)
    connecter_spectateur(client, testapp)
    client.post('/achat/insert/', data={"id_type_billet": ["3"], "date_jour": ["2026-10-10"]}, follow_redirects=True)
    with testapp.app_context():
        assert Acheter.query.one().date_jour_choisi is None
