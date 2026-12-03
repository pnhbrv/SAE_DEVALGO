"""Tests : arbre reel."""
from arbre_reel import LIGNES
from profils import ID, creerArbre

arbre = creerArbre()


def testNombreDeStylesEtDeGenres():
    """Vérifie qu'il y a 101 styles dont 13 genres racines."""
    racines = 0
    for _, _, parent in LIGNES:
        if parent is None:
            racines = racines + 1
    assert len(LIGNES) == 101
    assert racines == 13


def testLesNomsSontTousDifferents():
    """Vérifie que les noms de styles sont uniques."""
    # ID associe un nom à un id : deux styles de même nom n'auraient qu'une entrée
    assert len(ID) == 101


def testChaqueParentExiste():
    """Vérifie que chaque parent cité existe."""
    ids = []
    for id_style, _, parent in LIGNES:
        ids.append(id_style)
    for id_style, _, parent in LIGNES:
        if parent is not None:
            assert parent in ids


def testChaqueStyleArriveAUneRacineEnTroisEtapesMaximum():
    """Vérifie que l'arbre a au plus trois niveaux."""
    for id_style, _, _ in LIGNES:
        chemin = arbre.remonter(id_style)
        assert len(chemin) <= 3
        derniereEtape = chemin[-1][0]
        assert arbre.parent[derniereEtape] is None


def testExempleDeLaModelisation():
    """Vérifie le chemin donné en exemple dans la modélisation."""
    # l'exemple de MODELISATION.md : Garage revival -> Garage rock -> Rock
    noms = []
    for genre, _ in arbre.remonter(ID["Garage revival"]):
        noms.append(arbre.libelle[genre])
    assert noms == ["Garage revival", "Garage rock", "Rock"]
