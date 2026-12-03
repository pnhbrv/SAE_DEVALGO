"""Tests : scoring."""
from jeu_essai import ID, creerArbre
from scoring import SCORE_NEUTRE, scoreConcert, scoreGenre

arbre = creerArbre()

# un seul genre (1.3)


def testPreferenceDirecte():
    """Vérifie le score d'un genre noté."""
    prefs = {ID["Rock"]: 5}
    assert scoreGenre(arbre, prefs, ID["Rock"]) == 5


def testPreferenceHeriteeDuParent():
    """Vérifie l'héritage atténué de la note du parent."""
    prefs = {ID["Rock"]: 5}
    assert round(scoreGenre(arbre, prefs, ID["Folk rock"]), 2) == 2.5  # 5 / (1+1)
    assert round(scoreGenre(arbre, prefs, ID["Folk punk"]), 2) == 1.67  # 5 / (1+2)


def testLeRockSaufLeGarageRock():
    """Vérifie un sous-genre refusé dans un genre aimé."""
    prefs = {ID["Rock"]: 5, ID["Garage rock"]: -3}
    assert round(scoreGenre(arbre, prefs, ID["Punk rock"]), 2) == 2.5
    assert scoreGenre(arbre, prefs, ID["Garage rock"]) is None
    # Garage punk est un sous-genre de Garage rock : il hérite du refus
    assert scoreGenre(arbre, prefs, ID["Garage punk"]) is None


def testLaPreferenceLaPlusProcheGagne():
    """Vérifie que la note la plus proche l'emporte."""
    prefs = {ID["Rock"]: -2, ID["Punk rock"]: 4}
    assert scoreGenre(arbre, prefs, ID["Punk rock"]) == 4
    assert scoreGenre(arbre, prefs, ID["Pop punk"]) == 2  # 4 / (1+1)
    assert scoreGenre(arbre, prefs, ID["Folk rock"]) is None  # hérite de Rock = -2


def testUnePreferenceNegativeEcarteToutLeSousArbre():
    """Vérifie qu'un refus s'étend aux sous-genres."""
    prefs = {ID["Électro"]: -4}
    for nom in ["Électro", "Techno", "Minimal techno", "House", "Deep house"]:
        assert scoreGenre(arbre, prefs, ID[nom]) is None


def testAucunePreferenceDonneLeScoreNeutre():
    """Vérifie le score neutre sans préférence."""
    assert scoreGenre(arbre, {ID["Rock"]: 5}, ID["Pop"]) == SCORE_NEUTRE
    assert scoreGenre(arbre, {}, ID["Rock"]) == SCORE_NEUTRE


def testLeScoreNeutreEstPlusPetitQuUneVraiePreference():
    """Vérifie que le neutre reste sous une note héritée."""
    prefs = {ID["Rock"]: 1}  # la plus petite note positive
    assert scoreGenre(arbre, prefs, ID["Folk punk"]) > SCORE_NEUTRE  # 1/3 > 0.05


def testUnGenreProchePasseAvantUnGenreLointain():
    """Vérifie que le score diminue avec la distance."""
    prefs = {ID["Hip-hop"]: 5}
    assert scoreGenre(arbre, prefs, ID["Trap"]) > scoreGenre(arbre, prefs, ID["Cloud rap"])


def testGenreInconnuDonneLeScoreNeutre():
    """Vérifie le score d'un genre inconnu."""
    assert scoreGenre(arbre, {ID["Rock"]: 5}, 999) == SCORE_NEUTRE


# plusieurs genres (1.4)


def testUnGenreNegatifEcarteLeConcert():
    """Vérifie qu'un genre refusé écarte le concert."""
    prefs = {ID["Rock"]: 5, ID["Garage rock"]: -3}
    genres = [ID["Punk rock"], ID["Garage rock"]]
    assert scoreConcert(arbre, prefs, genres) is None


def testSansEcarterOnGardeLesGenresAcceptes():
    """Vérifie le score quand les refus n'écartent pas."""
    prefs = {ID["Rock"]: 5, ID["Garage rock"]: -3}
    genres = [ID["Punk rock"], ID["Garage rock"]]
    assert scoreConcert(arbre, prefs, genres, ecarterSiNegatif=False) == 2.5


def testTousLesGenresNegatifs():
    """Vérifie un concert dont tous les genres sont refusés."""
    prefs = {ID["Électro"]: -4}
    genres = [ID["Techno"], ID["House"]]
    assert scoreConcert(arbre, prefs, genres, ecarterSiNegatif=False) is None


def testStrategieMax():
    """Vérifie la stratégie maximum."""
    prefs = {ID["Rock"]: 5}
    genres = [ID["Rock"], ID["Punk rock"]]  # scores 5 et 2.5
    assert scoreConcert(arbre, prefs, genres, "max") == 5


def testStrategieMoyenne():
    """Vérifie la stratégie moyenne."""
    prefs = {ID["Rock"]: 5}
    genres = [ID["Rock"], ID["Punk rock"]]
    assert scoreConcert(arbre, prefs, genres, "moyenne") == 3.75


def testConcertSansGenre():
    """Vérifie le score d'un concert sans genre."""
    assert scoreConcert(arbre, {}, []) == SCORE_NEUTRE


def testFanDeHipHopQuiNAimePasLaPop():
    """Vérifie les concerts d'un fan de hip-hop refusant la pop."""
    prefs = {ID["Hip-hop"]: 5, ID["Pop"]: -2}
    assert scoreConcert(arbre, prefs, [ID["Trap"]]) == 2.5
    assert scoreConcert(arbre, prefs, [ID["Trap"], ID["Synth-pop"]]) is None
    assert scoreConcert(arbre, prefs, [ID["Trap"], ID["Synth-pop"]], ecarterSiNegatif=False) == 2.5
