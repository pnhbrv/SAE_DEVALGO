"""Tests : commands cli."""
from monApp.models import (Evenement, Groupe, Journee, Lieu, Spectateur, StyleMusical, TypeBillet)
from monApp.commands import hacher
from monApp.app import db


def testLoaddbCommand(runner, testapp):
    """Vérifie le chargement du jeu de données."""
    file = "monApp/data/data.yml"
    result = runner.invoke(args=["loaddb", file])
    assert result.exit_code == 0
    with testapp.app_context():
        assert Groupe.query.count() == 271
        assert StyleMusical.query.count() == 101
        assert Lieu.query.count() == 13
        assert Journee.query.count() == 6
        assert TypeBillet.query.count() == 4
        assert Spectateur.query.count() == 81
        assert Evenement.query.count() == 277
        unGroupe = Groupe.query.filter_by(nom_groupe="Migos").first()
        assert unGroupe.compositions.count() == 3
        assert db.session.get(Spectateur, 1).mot_de_passe == hacher("demo-emma")


def testSyncdbCommand(runner):
    """Vérifie la commande syncdb."""
    result = runner.invoke(args=["syncdb"])
    assert result.exit_code == 0
