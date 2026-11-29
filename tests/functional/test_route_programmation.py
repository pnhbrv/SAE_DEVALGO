import pytest
from tests.functional import login


@pytest.fixture
def donnees(runner):
    runner.invoke(args=["loaddb", "monApp/data/data.yml"])


def test_par_jour(client, donnees):
    response = client.get('/programmation/')
    assert response.status_code == 200
    assert b"programme-ligne" in response.data


def test_jour_choisi(client, donnees):
    assert b"Migos" in client.get('/programmation/?vue=jour&choix=2026-10-12').data


def test_apres_minuit_dans_la_journee_precedente(client, donnees):
    # concert de 01:00 le 11/10 rattaché à la journée du 10/10 (14h -> 4h)
    assert b"01:00" in client.get('/programmation/?vue=jour&choix=2026-10-10').data


def test_par_lieu(client, donnees):
    assert client.get('/programmation/?vue=lieu&choix=2').status_code == 200
    assert client.get('/programmation/?vue=lieu').status_code == 200


def test_par_artiste(client, donnees):
    assert b"Migos" in client.get('/programmation/?vue=artiste&choix=13').data
    assert client.get('/programmation/?vue=artiste').status_code == 200


def test_par_style(client, donnees):
    assert b"Migos" in client.get('/programmation/?vue=style&choix=3').data       # HipHop
    assert b"Migos" not in client.get('/programmation/?vue=style&choix=1').data   # Rock
    assert client.get('/programmation/?vue=style').status_code == 200


def test_evenement_non_public_masque(client, donnees):
    assert b"Interview" not in client.get('/programmation/?vue=jour&choix=2026-10-10').data


def test_vide(client, testapp):
    from monApp.app import db
    from monApp.models import Lieu
    with testapp.app_context():
        db.session.add(Lieu(nom_lieu="Salle vide", adresse="Orléans", jauge_max=10))
        db.session.commit()
    assert "Aucun événement programmé.".encode() in client.get('/programmation/?vue=lieu').data


def test_inscription_exige_connexion(client, donnees):
    response = client.post('/inscription/insert/', data={"id_evenement": 1})
    assert response.status_code == 302 and "/connexion/" in response.headers["Location"]


def post_inscription(client, email, mdp, id_evenement):
    login(client, email, mdp, "")
    return client.post('/inscription/insert/', data={"id_evenement": id_evenement}, follow_redirects=True)


def test_inscription_sans_billet_refusee(client, testapp, donnees):
    from monApp.app import db
    from monApp.commands import hacher
    from monApp.models import PreInscrire, Spectateur
    with testapp.app_context():
        db.session.add(Spectateur(nom="Neuf", prenom="Zoe", email="zoe@mail.com", mot_de_passe=hacher("zoe")))
        db.session.commit()
        id_zoe = Spectateur.query.filter_by(email="zoe@mail.com").one().id_spectateur
    assert b"aucun billet" in post_inscription(client, "zoe@mail.com", "zoe", 13).data
    with testapp.app_context():
        assert PreInscrire.query.filter_by(id_spectateur=id_zoe).count() == 0


def test_inscription_creneau_deja_pris(client, donnees):
    # Emma est déjà pré-inscrite à l'événement 1 : se réinscrire chevauche son propre créneau
    response = post_inscription(client, "emma.leroy@example.com", "demo-emma", 1)
    assert "déjà inscrit".encode() in response.data
