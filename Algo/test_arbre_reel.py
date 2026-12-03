from arbre_reel import LIGNES
from profils import ID, creer_arbre

arbre = creer_arbre()


def test_nombre_de_styles_et_de_genres():
    """Vérifie qu'il y a 101 styles dont 13 genres racines."""
    racines = 0
    for _, _, parent in LIGNES:
        if parent is None:
            racines = racines + 1
    assert len(LIGNES) == 101
    assert racines == 13


def test_les_noms_sont_tous_differents():
    """Vérifie que les noms de styles sont uniques."""
    # ID associe un nom à un id : deux styles de même nom n'auraient qu'une entrée
    assert len(ID) == 101


def test_chaque_parent_existe():
    """Vérifie que chaque parent cité existe."""
    ids = []
    for id_style, _, parent in LIGNES:
        ids.append(id_style)
    for id_style, _, parent in LIGNES:
        if parent is not None:
            assert parent in ids


def test_chaque_style_arrive_a_une_racine_en_trois_etapes_maximum():
    """Vérifie que l'arbre a au plus trois niveaux."""
    for id_style, _, _ in LIGNES:
        chemin = arbre.remonter(id_style)
        assert len(chemin) <= 3
        derniere_etape = chemin[-1][0]
        assert arbre.parent[derniere_etape] is None


def test_exemple_de_la_modelisation():
    """Vérifie le chemin donné en exemple dans la modélisation."""
    # l'exemple de MODELISATION.md : Garage revival -> Garage rock -> Rock
    noms = []
    for genre, _ in arbre.remonter(ID["Garage revival"]):
        noms.append(arbre.libelle[genre])
    assert noms == ["Garage revival", "Garage rock", "Rock"]
