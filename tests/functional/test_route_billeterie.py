# Tests de la page de billetterie [Source : TP 1 — test_index ; TP 5 — tests des routes ; maquette billetterie]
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


def ajouter_journees(testapp, nb=2):
    """Ajoute des journées de festival."""
    with testapp.app_context():
        db.session.add_all([Journee(date(2026, 10, 10 + i), time(14), time(4)) for i in range(nb)])
        db.session.commit()


def test_billeterie_demande_connexion(client):
    """Vérifie que la billetterie exige une connexion."""
    response = client.get('/billeterie/', follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == "/connexion/"
    assert "Veuillez vous connecter pour accéder à la billetterie.".encode() in response.data


def test_billeterie_get_defaut(client, testapp):
    """Vérifie la page sans billet en base."""
    connecter_spectateur(client, testapp)
    response = client.get('/billeterie/')
    assert response.status_code == 200
    assert "Billeterie".encode() in response.data
    assert "Voici les formules disponibles !".encode() in response.data
    assert "Pass 1 jour".encode() in response.data
    assert "Pass 2 jours".encode() in response.data
    assert "Pass étudiant".encode() in response.data
    assert "Pass tout festival".encode() in response.data
    assert "35.00€*".encode() in response.data
    assert "60.00€*".encode() in response.data
    assert "25.00€*".encode() in response.data
    assert "120.00€*".encode() in response.data
    assert "Sélectionner".encode() in response.data
    assert "*Accès aux Événements payants".encode() in response.data
    assert b'href="/billeterie/"' in response.data
    assert "Confirmer mon choix".encode() not in response.data
    assert "Evenements".encode() in response.data
    assert "Programmation".encode() in response.data
    assert "Artiste".encode() in response.data
    assert "Mon espace".encode() in response.data


def test_billeterie_avec_bdd(client, testapp):
    """Vérifie l'affichage des billets de la base."""
    with testapp.app_context():
        db.session.add(TypeBillet(libelle="Pass 1 jour", prix=19.99))
        db.session.add(TypeBillet(libelle="Pass VIP", prix=99.99))
        db.session.commit()

    connecter_spectateur(client, testapp)
    response = client.get('/billeterie/')
    assert response.status_code == 200
    assert "Pass 1 jour".encode() in response.data
    assert "Pass VIP".encode() in response.data
    assert "99.99€*".encode() in response.data


def test_billetterie_alias(client, testapp):
    """Vérifie la seconde adresse de la billetterie."""
    connecter_spectateur(client, testapp)
    response = client.get('/billetterie/')
    assert response.status_code == 200
    assert "Billeterie".encode() in response.data


def test_selectionner_non_connecte(client):
    """Vérifie que la sélection exige une connexion."""
    response = client.get('/billeterie/selection/1/', follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == "/connexion/"
    assert "Veuillez vous connecter pour réserver votre billet.".encode() in response.data
    assert b'value="/billeterie/selection/1/"' in response.data


def test_selectionner_connecte(client, testapp):
    """Vérifie la sélection d'un billet."""
    with testapp.app_context():
        t = TypeBillet(libelle="Pass 1 jour", prix=19.99)
        db.session.add(t)
        db.session.commit()
        id_billet = t.id_type_billet

    ajouter_journees(testapp)
    connecter_spectateur(client, testapp)
    response = client.get(f'/billeterie/selection/{id_billet}/?jour=2026-10-10', follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == "/billeterie/"
    assert "Vous avez sélectionné : Pass 1 jour.".encode() in response.data
    assert b"carte-billet-selectionnee" in response.data
    assert "Désélectionner".encode() in response.data
    assert "Confirmer mon choix".encode() in response.data
    assert b'href="/paiement/"' in response.data


def test_selectionner_pass_selectionne_peut_etre_retire(client, testapp):
    """Vérifie le retrait d'un pass sélectionné."""
    with testapp.app_context():
        db.session.add(TypeBillet(libelle="Pass 1 jour", prix=19.99))
        db.session.commit()

    ajouter_journees(testapp)
    connecter_spectateur(client, testapp)
    client.get('/billeterie/selection/1/?jour=2026-10-10')
    response = client.get('/billeterie/selection/1/', follow_redirects=True)

    assert response.status_code == 200
    assert "Vous avez retiré : Pass 1 jour.".encode() in response.data
    assert b"carte-billet-selectionnee" not in response.data


def test_selectionner_billet_inconnu(client, testapp):
    """Vérifie le refus d'un billet inconnu."""
    connecter_spectateur(client, testapp)
    response = client.get('/billeterie/selection/999/', follow_redirects=True)
    assert response.status_code == 200
    assert response.request.path == "/billeterie/"
    assert b"pas disponible." in response.data


def test_selectionner_formule_de_demo_sans_bdd(client, testapp):
    """Vérifie la sélection d'une formule de démonstration."""
    ajouter_journees(testapp)
    connecter_spectateur(client, testapp)
    response = client.get('/billeterie/selection/1/?jour=2026-10-10', follow_redirects=True)
    assert response.status_code == 200
    assert "Vous avez sélectionné : Pass 1 jour.".encode() in response.data


def test_selectionner_quantite_via_popup(client, testapp):
    """Vérifie le choix de la quantité."""
    with testapp.app_context():
        db.session.add(TypeBillet(libelle="Pass 1 jour", prix=19.99))
        db.session.commit()

    ajouter_journees(testapp)
    connecter_spectateur(client, testapp)
    response = client.post('/billeterie/selection/1/',
                           data={
                               "quantite": "3",
                               "jour": "2026-10-11"
                           },
                           follow_redirects=True)
    assert response.status_code == 200
    assert "Quantité sélectionnée pour Pass 1 jour : 3.".encode() in response.data
    assert "Pass sélectionné (x3)".encode() in response.data
    assert "Jour : Dimanche 11 Octobre".encode() in response.data
    assert b"quantite-stepper" in response.data

    response = client.post('/billeterie/selection/1/', data={"quantite": "0"}, follow_redirects=True)
    assert response.status_code == 200
    assert "Vous avez retiré : Pass 1 jour.".encode() in response.data
    assert b"carte-billet-selectionnee" not in response.data


def test_selectionner_quantite_invalide(client, testapp):
    """Vérifie le refus d'une quantité invalide."""
    connecter_spectateur(client, testapp)
    response = client.post('/billeterie/selection/1/', data={"quantite": "abc"}, follow_redirects=True)
    assert response.status_code == 200
    assert "Quantité invalide.".encode() in response.data


def ajouter_pass(testapp):
    """Ajoute trois types de pass."""
    with testapp.app_context():
        db.session.add_all([
            TypeBillet(libelle="Pass 1 jour", prix=19.99),
            TypeBillet(libelle="Pass 2 jours", prix=34.99),
            TypeBillet(libelle="Pass festival", prix=79.99)
        ])
        db.session.commit()


def test_selectionner_exige_un_jour_valide(client, testapp):
    """Vérifie le refus d'un jour invalide."""
    ajouter_pass(testapp)
    ajouter_journees(testapp)
    connecter_spectateur(client, testapp)
    for jour in ("", "n'importe quoi", "2030-01-01"):
        response = client.post('/billeterie/selection/1/', data={"quantite": "1", "jour": jour}, follow_redirects=True)
        assert "Choisissez le jour de votre Pass 1 jour.".encode() in response.data
        assert b"carte-billet-selectionnee" not in response.data


def test_pass_festival_sans_choix_de_jour(client, testapp):
    """Vérifie que le pass festival ne demande pas de jour."""
    ajouter_pass(testapp)
    connecter_spectateur(client, testapp)
    response = client.post('/billeterie/selection/3/', data={"quantite": "1"}, follow_redirects=True)
    assert "Pass sélectionné (x1)".encode() in response.data


def test_pass_2_jours_ne_peut_pas_commencer_le_dernier_jour(client, testapp):
    """Vérifie les jours de départ du pass 2 jours."""
    ajouter_pass(testapp)
    ajouter_journees(testapp, 3)  # 10, 11 et 12 octobre
    connecter_spectateur(client, testapp)
    response = client.post('/billeterie/selection/2/',
                           data={
                               "quantite": "1",
                               "jour": "2026-10-12"
                           },
                           follow_redirects=True)
    assert "Choisissez le jour de votre Pass 2 jours.".encode() in response.data
    response = client.post('/billeterie/selection/2/',
                           data={
                               "quantite": "1",
                               "jour": "2026-10-11"
                           },
                           follow_redirects=True)
    assert "À partir du Dimanche 11 Octobre".encode() in response.data


def test_billeterie_propose_les_jours_du_festival(client, testapp):
    """Vérifie les jours proposés."""
    ajouter_pass(testapp)
    ajouter_journees(testapp, 3)
    connecter_spectateur(client, testapp)
    page = client.get('/billeterie/').data
    assert page.count(b'name="jour"') == 2  # Pass 1 jour et Pass 2 jours, pas le pass festival
    assert b'value="2026-10-12"' in page  # proposé pour le pass 1 jour
