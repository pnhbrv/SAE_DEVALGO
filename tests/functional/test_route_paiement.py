from monApp.app import db
from monApp.commands import hacher
from datetime import date, time
from monApp.models import Journee, Spectateur, TypeBillet
from tests.functional import login


def connecter_spectateur(client, testapp):
    """Crée un spectateur et le connecte."""
    with testapp.app_context():
        db.session.add(Spectateur(
            nom="Dubois",
            prenom="Jean",
            email="jean@mail.com",
            mot_de_passe=hacher("jean"),
        ))
        db.session.commit()
    login(client, "jean@mail.com", "jean", "")


def test_paiement_demande_connexion(client):
    """Vérifie que le paiement exige une connexion."""
    response = client.get('/paiement/?id_type_billet=1', follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == "/connexion/"
    assert "Veuillez vous connecter pour accéder au paiement.".encode() in response.data
    assert b'value="/paiement/?id_type_billet=1"' in response.data


def test_paiement_affiche_pass_selectionnes_et_total(client, testapp):
    """Vérifie les pass affichés et le total."""
    with testapp.app_context():
        db.session.add_all([
            TypeBillet(libelle="Pass 1 jour", prix=35.00),
            TypeBillet(libelle="Pass étudiant", prix=25.00),
        ])
        db.session.commit()

    connecter_spectateur(client, testapp)
    response = client.get('/paiement/?id_type_billet=1&id_type_billet=2')

    assert response.status_code == 200
    assert "Pass 1 jour".encode() in response.data
    assert "Pass étudiant".encode() in response.data
    assert "60.00€".encode() in response.data
    assert b'Paiement</a>' not in response.data
    assert "Le paiement sera activé après l’intégration".encode() not in response.data
    assert "Confirmer le paiement".encode() in response.data


def test_paiement_retrouve_la_selection_de_billetterie(client, testapp):
    """Vérifie la reprise de la sélection."""
    with testapp.app_context():
        db.session.add(TypeBillet(libelle="Pass 1 jour", prix=35.00))
        db.session.add(Journee(date(2026, 10, 10), time(14), time(4)))
        db.session.commit()

    connecter_spectateur(client, testapp)
    client.get('/billeterie/selection/1/?jour=2026-10-10')
    response = client.get('/paiement/')

    assert response.status_code == 200
    assert "Pass 1 jour".encode() in response.data
    assert "Jour : Samedi 10 Octobre".encode() in response.data
    assert "35.00€".encode() in response.data
    assert "Pass sélectionné".encode() in response.data


def test_paiement_sans_pass_affiche_un_message(client, testapp):
    """Vérifie le message sans pass."""
    connecter_spectateur(client, testapp)
    response = client.get('/paiement/')

    assert response.status_code == 200
    assert "Aucun billet sélectionné".encode() in response.data
    assert b'<button class="paiement-total" type="submit" disabled>' in response.data


def test_paiement_refuse_un_pass_indisponible(client, testapp):
    """Vérifie le refus d'un pass indisponible."""
    connecter_spectateur(client, testapp)
    response = client.get('/paiement/?id_type_billet=999')

    assert response.status_code == 200
    assert "Un ou plusieurs billets ne sont plus disponibles.".encode() in response.data
