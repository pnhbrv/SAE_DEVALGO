"""Tests : cache."""
from datetime import datetime
from cache import CacheRecommandations, recommander
from jeu_essai import ID, creerArbre
from jeux_essai_planning import (
    PROGRAMMATION_JOURNEE,
    PROFIL_ELECTRO,
    PROFIL_FAN_DE_TOUT,
    PROFIL_RAP,
    PROFIL_REFUSE_TOUT,
    PROFIL_ROCK,
    PROFIL_SANS_PREFERENCE,
)
from modeles import Concert
from planning import sontCompatibles

arbre = creerArbre()


def listeIds(selection):
    """Renvoie les ids des concerts sélectionnés."""
    ids = []
    for concert in selection:
        ids.append(concert.id)
    return ids


# prog de test
CONCERTS = [
    Concert(id=1, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 30), genres=[ID["Rock"]]),
    Concert(id=2, debut=datetime(2026, 7, 10, 17, 0), fin=datetime(2026, 7, 10, 18, 30), genres=[ID["Hip-hop"]]),
    Concert(id=3, debut=datetime(2026, 7, 10, 19, 0), fin=datetime(2026, 7, 10, 20, 30), genres=[ID["Techno"]]),
]


def testLeCacheRenvoieDirectementSansRecalculer():
    """Vérifie que le cache rend le résultat déjà calculé."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    # premier appel : on calcule et on met en cache
    res1, score1 = recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)

    assert cache.estValide(1, versionProgActuelle=1)
    resCache, scoreCache = cache.obtenir(1)
    assert resCache == res1
    assert scoreCache == score1

    # deuxième appel : doit renvoyer le même résultat depuis le cache
    res2, score2 = recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)
    assert res2 == res1
    assert score2 == score1


def testLeCacheEstInvalideSiLaProgrammationChange():
    """Vérifie qu'une nouvelle programmation invalide le cache."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    # calcul avec la v1 de la prog
    recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)
    assert cache.estValide(1, versionProgActuelle=1) is True

    # la prog passe en v2 (concert modifié)
    assert cache.estValide(1, versionProgActuelle=2) is False


def testLeCacheEstInvalideSiLesPreferencesChangent():
    """Vérifie que de nouvelles préférences invalident le cache."""
    cache = CacheRecommandations()
    prefsV1 = {ID["Rock"]: 5}

    # calcul avec les prefs à la date 100
    recommander(1, arbre, prefsV1, CONCERTS, cache=cache, versionProg=1, datePrefs=100)
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=100) is True

    # prefs modifiées à 150 : le cache est périmé
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=150) is False


def testInvalidationManuelleDuCache():
    """Vérifie l'invalidation d'un spectateur."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)
    recommander(2, arbre, prefs, CONCERTS, cache=cache, versionProg=1)

    # on invalide juste le spectateur 1
    cache.invalider(1)
    assert cache.obtenir(1) is None
    assert cache.obtenir(2) is not None

    # on invalide tout le monde
    cache.invalider()
    assert cache.obtenir(2) is None


def testRecommanderFonctionneSansCache():
    """Vérifie la recommandation sans cache."""
    prefs = {ID["Rock"]: 5}
    res, score = recommander(1, arbre, prefs, CONCERTS, cache=None)
    assert len(res) > 0
    assert score > 0


def testDeuxSpectateursOntChacunLeurRecommandation():
    """Vérifie que chaque spectateur a sa propre entrée."""
    cache = CacheRecommandations()
    prefsRock = {ID["Rock"]: 5, ID["Hip-hop"]: -5}
    prefsRap = {ID["Hip-hop"]: 5, ID["Rock"]: -5}

    # spectateur 1 : rock
    res1, _ = recommander(1, arbre, prefsRock, CONCERTS, cache=cache)
    # spectateur 2 : rap
    res2, _ = recommander(2, arbre, prefsRap, CONCERTS, cache=cache)

    assert 1 in listeIds(res1)
    assert 2 not in listeIds(res1)

    assert 2 in listeIds(res2)
    assert 1 not in listeIds(res2)


def testLeCacheEviteVraimentLeRecalcul():
    """Vérifie qu'un second appel ne recalcule pas."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    res1, score1 = recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)
    dateCalculInitiale = cache.entrees[1]["date_calcul"]

    # liste vide mais même version_prog : doit renvoyer l'ancien résultat du cache
    res2, score2 = recommander(1, arbre, prefs, [], cache=cache, versionProg=1)
    assert res2 == res1
    assert score2 == score1
    assert cache.entrees[1]["date_calcul"] == dateCalculInitiale


def testCacheAvecResultatVide():
    """Vérifie qu'un résultat vide est aussi mis en cache."""
    cache = CacheRecommandations()
    res, score = recommander(1, arbre, PROFIL_REFUSE_TOUT, PROGRAMMATION_JOURNEE, cache=cache, versionProg=1)
    assert res == []
    assert score == 0.0
    assert cache.estValide(1, versionProgActuelle=1) is True
    assert cache.obtenir(1) == ([], 0.0)


def testCacheDatePrefsCasLimites():
    """Vérifie les cas limites sur la date des préférences."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    # cache sans date_prefs : périmé si on donne une date après
    recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1, datePrefs=None)
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=100) is False

    # cache daté à 100 : valide pour <= 100 ou None, périmé pour > 100
    recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1, datePrefs=100)
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=None) is True
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=90) is True
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=100) is True
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=101) is False


def testInvaliderSpectateurInconnuNePlantePas():
    """Vérifie qu'invalider un inconnu est sans effet."""
    cache = CacheRecommandations()
    cache.invalider(999)
    assert cache.obtenir(999) is None


def testRecommanderJourneeRealistePlusieursProfils():
    """Vérifie la recommandation sur une journée pour plusieurs profils."""
    cache = CacheRecommandations()

    # profil rock (sauf garage rock) avec 15 min de trajet
    resRock, scoreRock = recommander(1,
                                     arbre,
                                     PROFIL_ROCK,
                                     PROGRAMMATION_JOURNEE,
                                     cache=cache,
                                     versionProg=1,
                                     trajets=15)
    idsRock = listeIds(resRock)
    assert 5 not in idsRock  # garage rock écarté
    assert 15 not in idsRock  # garage punk hérite de garage rock -> écarté
    assert scoreRock > 0
    for i in range(len(resRock) - 1):
        assert sontCompatibles(resRock[i], resRock[i + 1], trajet=15)

    # sans filtre sur genre négatif, le concert 5 passe
    resRockSouple, _ = recommander(2, arbre, PROFIL_ROCK, PROGRAMMATION_JOURNEE, ecarterSiNegatif=False, trajets=15)
    assert 5 in listeIds(resRockSouple)

    # profil électro (sauf techno)
    resElectro, _ = recommander(3, arbre, PROFIL_ELECTRO, PROGRAMMATION_JOURNEE, cache=cache, versionProg=1, trajets=15)
    idsElectro = listeIds(resElectro)
    assert 12 not in idsElectro  # techno écartée
    assert 14 in idsElectro  # house après minuit
    assert 16 in idsElectro  # électro / house jusqu'à 4h

    # profil rap (sauf pop)
    resRap, _ = recommander(4, arbre, PROFIL_RAP, PROGRAMMATION_JOURNEE, cache=cache, versionProg=1, trajets=15)
    idsRap = listeIds(resRap)
    assert 2 not in idsRap  # pop écartée
    assert 9 not in idsRap  # synth-pop écartée
    assert 13 in idsRap  # hip-hop / cloud rap après minuit

    # profil sans préférence : planning complet avec score neutre (0.05)
    resNeutre, scoreNeutre = recommander(5, arbre, PROFIL_SANS_PREFERENCE, PROGRAMMATION_JOURNEE, trajets=15)
    assert len(resNeutre) > 0
    assert scoreNeutre == round(0.05 * len(resNeutre), 4)

    # fan de tout vs refuse tout
    _, scoreFan = recommander(6, arbre, PROFIL_FAN_DE_TOUT, PROGRAMMATION_JOURNEE, trajets=15)
    resRefus, scoreRefus = recommander(7, arbre, PROFIL_REFUSE_TOUT, PROGRAMMATION_JOURNEE, trajets=15)
    assert scoreFan > scoreNeutre
    assert resRefus == []
    assert scoreRefus == 0.0
