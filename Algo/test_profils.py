"""Tests : profils."""
from profils import (CHLOE, EMMA, FAN_DE_TOUT, ID, LOUIS, REFUSE_TOUT, SANS_PREFERENCE, THOMAS, creerArbre, preferences)
from scoring import SCORE_NEUTRE, scoreConcert, scoreGenre

arbre = creerArbre()


def classer(profil, concerts):
    """concerts est une liste de (nom du concert, [ids des genres]).
    Renvoie les (nom, score) du meilleur au moins bon, sans les concerts écartés."""
    resultat = []
    for nom, genres in concerts:
        score = scoreConcert(arbre, profil, genres)
        if score is not None:
            resultat.append((score, nom))
    resultat.sort(reverse=True)

    classement = []
    for score, nom in resultat:
        classement.append((nom, score))
    return classement


# Emma : le rock, sauf le garage rock


def testEmmaAimeLeRockEtSesSousGenres():
    """Vérifie les scores rock d'Emma."""
    assert scoreGenre(arbre, EMMA, ID["Rock"]) == 5
    assert round(scoreGenre(arbre, EMMA, ID["Rock psychédélique"]), 2) == 2.5  # 5 / (1+1)
    assert round(scoreGenre(arbre, EMMA, ID["Pop punk"]), 2) == 1.67  # 5 / (1+2)


def testEmmaRefuseLeGarageRockEtSesSousGenres():
    """Vérifie le refus du garage rock par Emma."""
    assert scoreGenre(arbre, EMMA, ID["Garage rock"]) is None
    assert scoreGenre(arbre, EMMA, ID["Garage revival"]) is None


def testEmmaAimeUnPeuLeHipHop():
    """Vérifie le score hip-hop d'Emma."""
    assert scoreGenre(arbre, EMMA, ID["Trap"]) == 1  # 2 / (1+1)
    assert scoreGenre(arbre, EMMA, ID["Jazz"]) == SCORE_NEUTRE


# Louis : l'électro, mais pas la techno


def testLouisAimeLElectroSaufLaTechno():
    """Vérifie les scores électro de Louis."""
    assert scoreGenre(arbre, LOUIS, ID["House"]) == 2  # 4 / (1+1)
    assert round(scoreGenre(arbre, LOUIS, ID["Brostep"]), 2) == 1.33  # 4 / (1+2)
    assert scoreGenre(arbre, LOUIS, ID["Techno"]) is None
    assert scoreGenre(arbre, LOUIS, ID["Minimal techno"]) is None


def testLouisNAPasDePreferencePourLeRock():
    """Vérifie que le rock est neutre pour Louis."""
    assert scoreGenre(arbre, LOUIS, ID["Rock"]) == SCORE_NEUTRE


# Chloé : le hip-hop, mais pas la pop


def testChloeUnSeulGenre():
    """Vérifie les scores de Chloé sur un genre."""
    assert scoreGenre(arbre, CHLOE, ID["Trap"]) == 2.5  # 5 / (1+1)
    assert scoreGenre(arbre, CHLOE, ID["Indie pop"]) is None


def testChloeConcertTrapEtIndiePop():
    """Vérifie un concert mêlant un genre aimé et un refusé."""
    genres = [ID["Trap"], ID["Indie pop"]]
    assert scoreConcert(arbre, CHLOE, genres) is None
    assert scoreConcert(arbre, CHLOE, genres, ecarterSiNegatif=False) == 2.5


# Thomas : seulement le punk rock


def testThomasAimeLePunkRockEtSesSousGenres():
    """Vérifie les scores punk rock de Thomas."""
    assert scoreGenre(arbre, THOMAS, ID["Punk rock"]) == 5
    assert scoreGenre(arbre, THOMAS, ID["Pop punk"]) == 2.5  # 5 / (1+1)


def testThomasNAimePasLeRockEnGeneral():
    """Vérifie que la note ne remonte pas vers le parent."""
    # la préférence se transmet vers le bas de l'arbre, pas vers le haut
    assert scoreGenre(arbre, THOMAS, ID["Rock"]) == SCORE_NEUTRE
    assert scoreGenre(arbre, THOMAS, ID["Garage revival"]) == SCORE_NEUTRE


# cas limites


def testSansAucunePreferenceToutEstNeutre():
    """Vérifie les scores d'un profil vide."""
    for nom in ["Rock", "Trap", "Jazz", "Brostep"]:
        assert scoreGenre(arbre, SANS_PREFERENCE, ID[nom]) == SCORE_NEUTRE


def testFanDeTout():
    """Vérifie les scores d'un profil qui aime tout."""
    assert scoreGenre(arbre, FAN_DE_TOUT, ID["Hip-hop"]) == 5
    assert scoreGenre(arbre, FAN_DE_TOUT, ID["Trap"]) == 2.5  # 5 / (1+1)
    assert round(scoreGenre(arbre, FAN_DE_TOUT, ID["Garage revival"]), 2) == 1.67  # 5 / (1+2)


def testCeluiQuiRefuseToutNAAucunConcert():
    """Vérifie qu'un profil qui refuse tout n'a aucun score."""
    for nom in ["Rock", "Trap", "Jazz", "Brostep", "Chanson réaliste"]:
        assert scoreGenre(arbre, REFUSE_TOUT, ID[nom]) is None


def testGenreDuHautNegatifEtSousGenrePositif():
    """Vérifie qu'un sous-genre aimé l'emporte sur son parent refusé."""
    profil = preferences({"Rock": -3, "Punk rock": 4})
    assert scoreGenre(arbre, profil, ID["Punk rock"]) == 4
    assert scoreGenre(arbre, profil, ID["Pop punk"]) == 2  # 4 / (1+1)
    assert scoreGenre(arbre, profil, ID["Rock psychédélique"]) is None  # hérite du refus du Rock


def testGenreInconnuEtConcertSansGenre():
    """Vérifie le score neutre d'un genre inconnu ou absent."""
    assert scoreConcert(arbre, EMMA, [99999]) == SCORE_NEUTRE
    assert scoreConcert(arbre, EMMA, []) == SCORE_NEUTRE


def testPlusieursGenresMaxEtMoyenne():
    """Vérifie les stratégies maximum et moyenne."""
    genres = [ID["Rock psychédélique"], ID["Trap"]]  # scores 2.5 et 1
    assert scoreConcert(arbre, EMMA, genres) == 2.5
    assert scoreConcert(arbre, EMMA, genres, strategie="moyenne") == 1.75


# classement des concerts d'un festivalier


def testClassementDesConcertsDEmma():
    """Vérifie le classement des concerts d'Emma."""
    concerts = [
        ("Concert jazz", [ID["Jazz"]]),
        ("Concert garage", [ID["Garage rock"]]),
        ("Concert rock", [ID["Rock"]]),
        ("Concert trap", [ID["Trap"]]),
    ]
    # le concert de garage rock est écarté
    assert classer(EMMA, concerts) == [("Concert rock", 5), ("Concert trap", 1), ("Concert jazz", 0.05)]
