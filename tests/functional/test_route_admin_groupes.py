from monApp.app import db
from monApp.commands import hacher
from monApp.models import AvoirStyle, Groupe, Spectateur, StyleMusical
from tests.functional import login


def remplir_base(testapp):
    """Ajoute les comptes et un groupe de test."""
    with testapp.app_context():
        db.session.add(Spectateur(nom="Leroy", prenom="Emma", email="emma@mail.com", mot_de_passe=hacher("emma")))
        db.session.add(
            Spectateur(nom="Festiuto",
                       prenom="Admin",
                       email="admin@mail.com",
                       mot_de_passe=hacher("admin"),
                       est_admin=True))
        unStyle = StyleMusical(libelle_style="Rock")
        unStyle.set_id_style(1)
        db.session.add(unStyle)
        unGroupe = Groupe(nom_groupe="Muse")
        unGroupe.set_id_groupe(1)
        db.session.add(unGroupe)
        db.session.add(AvoirStyle(id_groupe=1, id_style=1))
        db.session.commit()


def test_groupes_before_login(client):
    """Vérifie que la liste exige une connexion."""
    response = client.get('/admin/groupes/')
    # vérifier redirection vers page Login
    assert response.status_code == 302
    assert "/connexion/?next=%2Fadmin%2Fgroupes%2F" in response.headers["Location"]


def test_groupes_interdit_a_un_spectateur(client, testapp):
    """Vérifie que les pages sont interdites à un spectateur."""
    remplir_base(testapp)
    login(client, "emma@mail.com", "emma", "")
    assert client.get('/admin/groupes/').status_code == 403
    assert client.get('/admin/groupe/').status_code == 403
    assert client.get('/admin/groupes/1/delete/').status_code == 403
    assert client.get('/admin/groupes/1/update/').status_code == 403


def test_groupes_after_login(client, testapp):
    """Vérifie la liste des groupes."""
    remplir_base(testapp)
    response = login(client, "admin@mail.com", "admin", "/admin/groupes/")
    assert response.status_code == 200
    assert b"Liste des artistes" in response.data
    assert b"Muse" in response.data
    assert b"Rock" in response.data
    assert b'href="/admin/groupes/1/delete/"' in response.data
    assert b'href="/admin/groupes/1/update/"' in response.data


def test_update_groupe_after_login(client, testapp):
    """Vérifie le formulaire de modification."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/groupes/1/update/')
    assert response.status_code == 200
    assert "Modification du groupe Muse".encode() in response.data
    # le formulaire est pré-rempli et les styles actuels sont affichés
    assert b'value="Muse"' in response.data
    assert b"Styles actuels" in response.data
    assert b"Rock" in response.data
    assert client.get('/admin/groupes/999/update/').status_code == 404


def test_create_groupe_after_login(client, testapp):
    """Vérifie le formulaire d'ajout."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/groupe/')
    assert response.status_code == 200
    assert b"Ajouter un groupe" in response.data
    assert b'name="nom_groupe"' in response.data
    # le style se choisit dans une liste
    assert b"Rock" in response.data


def test_delete_groupe_after_login(client, testapp):
    """Vérifie la page de suppression."""
    remplir_base(testapp)
    login(client, "admin@mail.com", "admin", "")
    response = client.get('/admin/groupes/1/delete/')
    assert response.status_code == 200
    assert "Suppression du groupe Muse".encode() in response.data
    assert client.get('/admin/groupes/999/delete/').status_code == 404
