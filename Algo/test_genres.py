"""Tests : genres."""
from genres import ArbreGenres, construireArbre
from jeu_essai import ID, creerArbre

arbre = creerArbre()


def nomsDuChemin(nomGenre):
    """Le chemin vers la racine, avec les noms au lieu des ids."""
    chemin = arbre.remonter(ID[nomGenre])
    return [(arbre.libelle[genre], distance) for genre, distance in chemin]


def testRemonterJusquALaRacine():
    """Vérifie la remontée d'un sous-genre jusqu'à sa racine."""
    assert nomsDuChemin("Garage punk") == [("Garage punk", 0), ("Garage rock", 1), ("Rock", 2)]


def testUneRacineNeRemontePas():
    """Vérifie qu'une racine est seule dans son chemin."""
    assert nomsDuChemin("Pop") == [("Pop", 0)]


def testGenreInconnu():
    """Vérifie le chemin d'un genre inconnu."""
    assert arbre.remonter(999) == [(999, 0)]


def testBoucleDansLesDonnees():
    """Vérifie qu'une boucle de parenté ne bloque pas la remontée."""
    # A a pour parent B et B a pour parent A : la remontée doit quand même s'arrêter
    a = ArbreGenres()
    a.ajouter(1, "A", 2)
    a.ajouter(2, "B", 1)
    assert len(a.remonter(1)) <= 3


def testConstruireArbreCommeLeSelectDeLaBase():
    """Vérifie la construction depuis des lignes de la base."""
    lignes = [(1, "Rock", None), (2, "Garage rock", 1), (3, "Garage punk", 2)]
    a = construireArbre(lignes)
    assert a.parent == {1: None, 2: 1, 3: 2}
    assert a.libelle[3] == "Garage punk"
