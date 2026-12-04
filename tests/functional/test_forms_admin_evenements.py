"""Tests : forms admin evenements."""
import datetime
from monApp.app import db
from monApp.models import Evenement, Groupe, Journee, Participer, PreferenceStyle
from monApp.recommandation import cache, concertsConseilles
from tests.functional import login
from tests.functional.test_route_admin_evenements import ajouterEvenement, ajouterLieu
from tests.functional.test_route_admin_groupes import remplirBase


def donneesEvenement(titre, debut):
    """Renvoie les champs du formulaire d'un événement."""
    return {
        "id_evenement": "1",
        "titre": titre,
        "type_evenement": "Concert",
        "date_heure_debut": debut,
        "duree": "90",
        "lieu": "1",
        "est_gratuit": "0",
        "est_public": "1",
        "temps_montage": "20"
    }


def testSaveEvenementSuccess(client, testapp):
    """Vérifie la modification d'un événement."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    with testapp.app_context():
        unAutre = Groupe(nom_groupe="Indochine")
        unAutre.setIdGroupe(2)
        db.session.add(unAutre)
        db.session.commit()
    login(client, "admin@mail.com", "admin", "")
    unFormulaire = donneesEvenement("Show Indochine", "2026-10-15T22:00")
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


def testSaveEvenementSansGroupeGardeLesGroupes(client, testapp):
    """Vérifie que les groupes sont conservés sans choix."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/evenement/save/", data=donneesEvenement("Show Rock", "2026-10-14T21:00"), follow_redirects=True)
    with testapp.app_context():
        assert Participer.query.filter_by(id_evenement=1, id_groupe=1).first() is not None


def testSaveEvenementApresMinuitDansLaJourneeDeLaVeille(client, testapp):
    """Vérifie le rattachement à la veille après minuit."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/evenement/save/", data=donneesEvenement("Show Rock", "2026-10-15T01:00"), follow_redirects=True)
    with testapp.app_context():
        # un concert à 1h du matin le 15 appartient à la journée du 14
        assert db.session.get(Evenement, 1).date_jour == datetime.date(2026, 10, 14)


def testSaveEvenementSansTitre(client, testapp):
    """Vérifie le refus d'un événement sans titre."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.post("/admin/evenement/save/",
                           data=donneesEvenement("", "2026-10-14T21:00"),
                           follow_redirects=True)
    assert b"list-group-item-danger" in response.data
    with testapp.app_context():
        assert db.session.get(Evenement, 1).titre == "Show Rock"


def testSaveEvenementInconnu(client, testapp):
    """Vérifie la modification d'un événement inconnu."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    login(client, "admin@mail.com", "admin", "")
    unFormulaire = donneesEvenement("Show Rock", "2026-10-14T21:00")
    unFormulaire["id_evenement"] = "999"
    assert client.post("/admin/evenement/save/", data=unFormulaire).status_code == 404


def testInsertEvenementChevauchementLieu(client, testapp):
    """Vérifie le refus de deux événements simultanés au même lieu."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    with testapp.app_context():
        unAutre = Groupe(nom_groupe="Indochine")
        unAutre.setIdGroupe(2)
        db.session.add(unAutre)
        db.session.commit()
    login(client, "admin@mail.com", "admin", "")
    # Show Rock est à 21h00 pour 60 min (jusqu'à 22h00) au lieu 1 : un événement à 21h30 avec montage chevauche
    response = client.post("/admin/evenement/insert/",
                           data={
                               "groupe": "2",
                               "titre": "Concert Conflit",
                               "type_evenement": "Concert",
                               "date_heure_debut": "2026-10-14T21:30",
                               "duree": "60",
                               "lieu": "1",
                               "est_gratuit": "0",
                               "est_public": "1",
                               "temps_montage": "10",
                               "temps_demontage": "10",
                           })
    assert response.status_code == 200
    assert "Un autre événement occupe déjà ce lieu".encode() in response.data
    with testapp.app_context():
        assert Evenement.query.count() == 1


def testInsertEvenementArriveeDepartGroupe(client, testapp):
    """Vérifie le respect de l'arrivée et du départ du groupe."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    with testapp.app_context():
        g = db.session.get(Groupe, 1)
        g.date_heure_arrivee = datetime.datetime(2026, 10, 15, 18, 0)
        g.date_heure_depart = datetime.datetime(2026, 10, 15, 22, 0)
        db.session.commit()
    login(client, "admin@mail.com", "admin", "")

    # Trop tôt (avant l'arrivée à 18h)
    respTot = client.post("/admin/evenement/insert/",
                          data={
                              "groupe": "1",
                              "titre": "Trop tôt",
                              "type_evenement": "Concert",
                              "date_heure_debut": "2026-10-15T17:00",
                              "duree": "60",
                              "lieu": "1",
                              "est_gratuit": "0",
                              "est_public": "1",
                          })
    assert "n'est pas encore arrivé".encode() in respTot.data or b"pas encore arriv" in respTot.data

    # Finit après le départ (21h30 + 60 min = 22h30 > 22h00)
    respTard = client.post("/admin/evenement/insert/",
                           data={
                               "groupe": "1",
                               "titre": "Trop tard",
                               "type_evenement": "Concert",
                               "date_heure_debut": "2026-10-15T21:30",
                               "duree": "60",
                               "lieu": "1",
                               "est_gratuit": "0",
                               "est_public": "1",
                           })
    assert "repart avant la fin".encode() in respTard.data


def testInsertEtSaveEvenementTempsReposGroupe(client, testapp):
    """Vérifie le temps de repos d'un groupe entre deux événements."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    with testapp.app_context():
        from monApp.models import Lieu
        autreLieu = Lieu(nom_lieu="Scène 2", adresse="Orléans", jauge_max=1000)
        autreLieu.setIdLieu(2)
        db.session.add(autreLieu)
        db.session.commit()
    login(client, "admin@mail.com", "admin", "")

    # Show Rock est au lieu 1 de 21h00 à 22h00 ; un 2e concert de Muse au lieu 2 à 22h10 avec 20 min de montage échoue
    resp = client.post("/admin/evenement/insert/",
                       data={
                           "groupe": "1",
                           "titre": "Deuxième Concert",
                           "type_evenement": "Concert",
                           "date_heure_debut": "2026-10-14T22:10",
                           "duree": "60",
                           "lieu": "2",
                           "est_gratuit": "0",
                           "est_public": "1",
                           "temps_montage": "20",
                       })
    assert "pas assez de temps entre deux événements".encode() in resp.data

    # Avant Show Rock (19h30 + 60 + 20 démontage = 20h50 > 21h00 si on ajoute 15 min démontage + 20 min)
    respAvant = client.post("/admin/evenement/insert/",
                            data={
                                "groupe": "1",
                                "titre": "Concert Avant",
                                "type_evenement": "Concert",
                                "date_heure_debut": "2026-10-14T20:00",
                                "duree": "50",
                                "lieu": "2",
                                "est_gratuit": "0",
                                "est_public": "1",
                                "temps_demontage": "20",
                            })
    assert "pas assez de temps entre deux événements".encode() in respAvant.data

    # En modifiant Show Rock lui-même à 21h15 (pas de conflit avec soi-même)
    respSave = client.post("/admin/evenement/save/",
                           data=donneesEvenement("Show Rock", "2026-10-14T21:15"),
                           follow_redirects=True)
    assert respSave.request.path == "/admin/evenements/"


def remplirCache(testapp):
    """Calcule des recommandations pour remplir le cache."""
    #Emma aime le rock : ses concerts conseillés sont calculés puis gardés dans le cache
    with testapp.app_context():
        db.session.add(PreferenceStyle(id_spectateur=1, id_style=1, note=5))
        db.session.commit()
        cache.invalider()
        concertsConseilles(1)
    assert cache.obtenir(1) is not None


def testInsertEvenementVideLeCache(client, testapp):
    """Vérifie que l'ajout vide le cache."""
    remplirBase(testapp)
    ajouterLieu(testapp)
    remplirCache(testapp)
    login(client, "admin@mail.com", "admin", "")
    unFormulaire = donneesEvenement("Show Muse", "2026-10-14T21:00")
    unFormulaire["groupe"] = "1"
    client.post("/admin/evenement/insert/", data=unFormulaire, follow_redirects=True)
    assert cache.obtenir(1) is None
    with testapp.app_context():
        # le nouveau concert est conseillé à Emma au prochain calcul
        evenements, _ = concertsConseilles(1)
        assert len(evenements) == 1
        assert evenements[0].titre == "Show Muse"


def testSaveEvenementVideLeCache(client, testapp):
    """Vérifie que la modification vide le cache."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    remplirCache(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/evenement/save/", data=donneesEvenement("Show Rock", "2026-10-14T22:00"), follow_redirects=True)
    assert cache.obtenir(1) is None


def testSaveEvenementSansTitreGardeLeCache(client, testapp):
    """Vérifie qu'une modification refusée garde le cache."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    remplirCache(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/evenement/save/", data=donneesEvenement("", "2026-10-14T22:00"), follow_redirects=True)
    # rien n'a été modifié : les recommandations sont toujours à jour
    assert cache.obtenir(1) is not None


def testEraseEvenementVideLeCache(client, testapp):
    """Vérifie que la suppression vide le cache."""
    remplirBase(testapp)
    ajouterEvenement(testapp)
    remplirCache(testapp)
    login(client, "admin@mail.com", "admin", "")
    client.post("/admin/evenement/erase/", data={"id_evenement": "1"}, follow_redirects=True)
    assert cache.obtenir(1) is None
    with testapp.app_context():
        # le concert supprimé n'est plus conseillé
        evenements, _ = concertsConseilles(1)
        assert evenements == []
