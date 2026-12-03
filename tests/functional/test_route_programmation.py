# fixtures pytest : demandées en paramètre pour préparer la base
# pylint: disable=redefined-outer-name,unused-argument
import pytest
from tests.functional import login


@pytest.fixture
def donnees(runner):
    """Charge le jeu de données complet."""
    runner.invoke(args=["loaddb", "monApp/data/data.yml"])


def test_par_jour(client, donnees):
    """Vérifie la programmation par jour."""
    response = client.get('/programmation/')
    assert response.status_code == 200
    assert b"programme-ligne" in response.data


def test_jour_choisi(client, donnees):
    """Vérifie le choix d'un jour."""
    assert b"Migos" in client.get('/programmation/?vue=jour&choix=2026-10-12').data


def test_apres_minuit_dans_la_journee_precedente(client, donnees):
    """Vérifie qu'un concert de nuit reste sur la veille."""
    # concert de 01:00 le 11/10 rattaché à la journée du 10/10 (14h -> 4h)
    assert b"01:00" in client.get('/programmation/?vue=jour&choix=2026-10-10').data


def test_par_lieu(client, donnees):
    """Vérifie la vue par lieu."""
    assert client.get('/programmation/?vue=lieu&choix=2').status_code == 200
    assert client.get('/programmation/?vue=lieu').status_code == 200


def test_par_artiste(client, donnees):
    """Vérifie la vue par artiste."""
    assert b"Migos" in client.get('/programmation/?vue=artiste&choix=13').data
    assert client.get('/programmation/?vue=artiste').status_code == 200


def test_par_style(client, donnees):
    """Vérifie la vue par style."""
    assert b"Migos" in client.get('/programmation/?vue=style&choix=3').data  # HipHop
    assert b"Migos" not in client.get('/programmation/?vue=style&choix=1').data  # Rock
    assert client.get('/programmation/?vue=style').status_code == 200


def test_evenement_non_public_masque(client, donnees):
    """Vérifie qu'un événement privé est masqué."""
    assert b"Interview" not in client.get('/programmation/?vue=jour&choix=2026-10-10').data


def test_vide(client, testapp):
    """Vérifie le message sans événement."""
    from monApp.app import db
    from monApp.models import Lieu
    with testapp.app_context():
        db.session.add(Lieu(nom_lieu="Salle vide", adresse="Orléans", jauge_max=10))
        db.session.commit()
    assert "Aucun événement programmé.".encode() in client.get('/programmation/?vue=lieu').data


def test_inscription_exige_connexion(client, donnees):
    """Vérifie que la pré-inscription exige une connexion."""
    response = client.post('/inscription/insert/', data={"id_evenement": 1})
    assert response.status_code == 302 and "/connexion/" in response.headers["Location"]


def post_inscription(client, email, mdp, id_evenement):
    """Se connecte puis demande une pré-inscription."""
    login(client, email, mdp, "")
    return client.post('/inscription/insert/', data={"id_evenement": id_evenement}, follow_redirects=True)


def test_inscription_sans_billet_refusee(client, testapp, donnees):
    """Vérifie le refus sans billet."""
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
    """Vérifie le refus d'une seconde inscription."""
    # Emma est déjà pré-inscrite à l'événement 1 : se réinscrire chevauche son propre créneau
    response = post_inscription(client, "emma.leroy@example.com", "demo-emma", 1)
    assert "déjà inscrit".encode() in response.data


def acheter_et_s_inscrire(client, testapp, libelle, jour_choisi, id_evenement):
    """Crée un billet puis demande une pré-inscription."""
    from datetime import datetime
    from monApp.app import db
    from monApp.commands import hacher
    from monApp.models import Acheter, DateAchat, PreInscrire, Spectateur, TypeBillet
    with testapp.app_context():
        db.session.add(Spectateur(nom="Billet", prenom="Jour", email="jour@mail.com", mot_de_passe=hacher("jour")))
        db.session.add(DateAchat(datetime(2026, 9, 1)))
        db.session.commit()
        id_spectateur = Spectateur.query.filter_by(email="jour@mail.com").one().id_spectateur
        id_billet = TypeBillet.query.filter_by(libelle=libelle).one().id_type_billet
        db.session.add(Acheter(id_spectateur, id_billet, datetime(2026, 9, 1), jour_choisi))
        db.session.commit()
    reponse = post_inscription(client, "jour@mail.com", "jour", id_evenement)
    with testapp.app_context():
        return reponse, PreInscrire.query.filter_by(id_spectateur=id_spectateur, id_evenement=id_evenement).count()


def test_billet_du_13_ne_permet_pas_de_s_inscrire_le_12(client, testapp, donnees):
    """Vérifie qu'un billet d'un autre jour est refusé."""
    from datetime import date
    reponse, nb = acheter_et_s_inscrire(client, testapp, "Pass 1 jour", date(2026, 10, 13),
                                        13)  # l'événement 13 est le 12/10
    assert nb == 0 and b"aucun billet" in reponse.data


def test_billet_du_jour_permet_de_s_inscrire(client, testapp, donnees):
    """Vérifie qu'un billet du jour est accepté."""
    from datetime import date
    _, nb = acheter_et_s_inscrire(client, testapp, "Pass 1 jour", date(2026, 10, 12), 13)
    assert nb == 1


def test_pass_2_jours_couvre_le_jour_choisi_et_le_suivant(client, testapp, donnees):
    """Vérifie la couverture du pass 2 jours."""
    from datetime import date
    _, nb = acheter_et_s_inscrire(client, testapp, "Pass 2 jours", date(2026, 10, 11), 13)  # 11 et 12 octobre
    assert nb == 1


def test_pass_festival_couvre_tous_les_jours(client, testapp, donnees):
    """Vérifie la couverture du pass festival."""
    _, nb = acheter_et_s_inscrire(client, testapp, "Pass festival", None, 13)
    assert nb == 1


def test_groupe_sans_photo_n_affiche_pas_d_image_cassee(client, testapp):
    """Vérifie l'affichage d'un groupe sans photo."""
    from datetime import date, datetime, time
    from monApp.app import db
    from monApp.models import Evenement, Groupe, Journee, Lieu, Participer
    with testapp.app_context():
        db.session.add_all([
            Journee(date(2026, 10, 10), time(14), time(4)),
            Lieu("Salle", "Orléans", 100),
            Groupe(nom_groupe="Sans Photo")
        ])
        db.session.commit()
        db.session.add(
            Evenement("Concert",
                      "Concert",
                      datetime(2026, 10, 10, 20),
                      60,
                      est_gratuit=True,
                      est_public=True,
                      date_jour=date(2026, 10, 10),
                      id_lieu=1))
        db.session.commit()
        db.session.add(Participer(id_groupe=1, id_evenement=1))
        db.session.commit()
    page = client.get('/programmation/').data
    assert b"Sans Photo" in page and b'src="None"' not in page and b"<img" not in page
