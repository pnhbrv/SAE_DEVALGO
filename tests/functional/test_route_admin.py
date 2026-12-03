from monApp.app import db
from monApp.commands import hacher
from monApp.models import Groupe, Spectateur
from tests.functional import login


def ajouter_comptes(testapp):
    """Ajoute un spectateur et un administrateur."""
    with testapp.app_context():
        db.session.add(Spectateur(nom="Leroy", prenom="Emma", email="emma@mail.com", mot_de_passe=hacher("emma")))
        db.session.add(
            Spectateur(nom="Festiuto",
                       prenom="Admin",
                       email="admin@mail.com",
                       mot_de_passe=hacher("admin"),
                       est_admin=True))
        db.session.add(Groupe(nom_groupe="Muse"))
        db.session.commit()


def test_admin_before_login(client):
    """Vérifie la redirection vers la connexion."""
    response = client.get('/admin/')
    # vérifier redirection vers page Login
    assert response.status_code == 302
    assert "/connexion/?next=%2Fadmin%2F" in response.headers["Location"]


def test_admin_interdit_a_un_spectateur(client, testapp):
    """Vérifie que l'espace est interdit à un spectateur."""
    ajouter_comptes(testapp)
    login(client, "emma@mail.com", "emma", "")
    response = client.get('/admin/')
    assert response.status_code == 403


def test_admin_after_login(client, testapp):
    """Vérifie le tableau de bord de l'administrateur."""
    ajouter_comptes(testapp)
    response = login(client, "admin@mail.com", "admin", "/admin/")
    assert response.status_code == 200
    assert response.request.path == "/admin/"
    assert b"Tableau de bord" in response.data
    assert b"Espace Administrateur" in response.data
    # un groupe et un seul spectateur (l'admin n'est pas compté)
    assert response.data.count(b"<td>1</td>") == 2


def test_lien_espace_admin_seulement_pour_l_admin(client, testapp):
    """Vérifie que le lien d'administration est réservé à l'admin."""
    ajouter_comptes(testapp)
    login(client, "emma@mail.com", "emma", "")
    response = client.get('/artistes/')
    assert b'href="/admin/"' not in response.data
    client.get('/deconnexion/')

    login(client, "admin@mail.com", "admin", "")
    response = client.get('/artistes/')
    assert b'href="/admin/"' in response.data


def test_stats_billets_acces(client, testapp):
    """Vérifie l'accès aux statistiques des billets."""
    from tests.functional.test_route_admin_groupes import remplir_base
    assert client.get('/admin/billets/').status_code == 302
    remplir_base(testapp)
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/billets/').status_code == 403
    client.get('/deconnexion/')
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/billets/')
    assert response.status_code == 200
    assert "Statistiques des billets".encode() in response.data


def test_billets_spectateur_recherche_ajout_suppression(client, testapp):
    """Vérifie la recherche, l'ajout et la suppression de billets."""
    from monApp.models import Acheter, TypeBillet
    from tests.functional.test_route_admin_groupes import remplir_base
    remplir_base(testapp)
    with testapp.app_context():
        unType = TypeBillet(libelle="Pass 1 jour", prix=30)
        unType.id_type_billet = 1
        db.session.add(unType)
        db.session.commit()
        idEmma = Spectateur.query.filter_by(email="emma@mail.com").one().id_spectateur
    # accès réservé
    assert client.get('/admin/billets/spectateurs/').status_code == 302
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/billets/spectateurs/').status_code == 403
    assert client.post(f'/admin/billets/spectateurs/{idEmma}/ajouter/', data={}).status_code == 403
    client.get('/deconnexion/')
    login(client, "admin@mail.com", "admin", "")
    # recherche : l'admin lui-même n'est pas listé
    response = client.get('/admin/billets/spectateurs/?recherche=emma')
    assert b"emma@mail.com" in response.data
    assert b"admin@mail.com" not in client.get('/admin/billets/spectateurs/?recherche=admin').data
    assert client.get('/admin/billets/spectateurs/999/').status_code == 404
    # ajout puis suppression
    assert client.post(f'/admin/billets/spectateurs/{idEmma}/ajouter/', data={"type_billet": "1"}).status_code == 302
    with testapp.app_context():
        unAchat = Acheter.query.filter_by(id_spectateur=idEmma).one()
        dateAchat = unAchat.date_achat.isoformat()
    assert b"Pass 1 jour" in client.get(f'/admin/billets/spectateurs/{idEmma}/').data
    assert b"<progress" in client.get('/admin/billets/').data
    client.post(f'/admin/billets/spectateurs/{idEmma}/supprimer/',
                data={
                    "id_type_billet": "1",
                    "date_achat": dateAchat
                })
    with testapp.app_context():
        assert Acheter.query.filter_by(id_spectateur=idEmma).count() == 0
