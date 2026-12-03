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


# programmation d'essai
CONCERTS = [
    Concert(id=1, debut=datetime(2026, 7, 10, 16, 0), fin=datetime(2026, 7, 10, 17, 30), genres=[ID["Rock"]]),
    Concert(id=2, debut=datetime(2026, 7, 10, 17, 0), fin=datetime(2026, 7, 10, 18, 30), genres=[ID["Hip-hop"]]),
    Concert(id=3, debut=datetime(2026, 7, 10, 19, 0), fin=datetime(2026, 7, 10, 20, 30), genres=[ID["Techno"]]),
]


def testLeCacheRenvoieDirectementSansRecalculer():
    """Vérifie que le cache rend le résultat déjà calculé."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    # premier appel : calcul et mise en cache
    res1, score1 = recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)

    assert cache.estValide(1, versionProgActuelle=1)
    resCache, scoreCache = cache.obtenir(1)
    assert resCache == res1
    assert scoreCache == score1

    # deuxième appel : doit renvoyer exactement le même résultat issu du cache
    res2, score2 = recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)
    assert res2 == res1
    assert score2 == score1


def testLeCacheEstInvalideSiLaProgrammationChange():
    """Vérifie qu'une nouvelle programmation invalide le cache."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    # calcul avec la version 1 de la programmation
    recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)
    assert cache.estValide(1, versionProgActuelle=1) is True

    # la programmation passe en version 2 (organisateur a modifié un concert)
    assert cache.estValide(1, versionProgActuelle=2) is False


def testLeCacheEstInvalideSiLesPreferencesChangent():
    """Vérifie que de nouvelles préférences invalident le cache."""
    cache = CacheRecommandations()
    prefsV1 = {ID["Rock"]: 5}

    # calcul avec les préférences datées de 100
    recommander(1, arbre, prefsV1, CONCERTS, cache=cache, versionProg=1, datePrefs=100)
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=100) is True

    # le festivalier modifie ses préférences à la date 150 : le cache est périmé
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=150) is False


def testInvalidationManuelleDuCache():
    """Vérifie l'invalidation d'un spectateur."""
    cache = CacheRecommandations()
    prefs = {ID["Rock"]: 5}

    recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1)
    recommander(2, arbre, prefs, CONCERTS, cache=cache, versionProg=1)

    # invalider uniquement le spectateur 1
    cache.invalider(1)
    assert cache.obtenir(1) is None
    assert cache.obtenir(2) is not None

    # invalider tout le monde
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

    # spectateur 1 aime le rock
    res1, _ = recommander(1, arbre, prefsRock, CONCERTS, cache=cache)
    # spectateur 2 aime le rap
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

    # On passe une liste vide tout en gardant la même version_prog :
    # si le cache est bien utilisé, on récupère l'ancien résultat sans recalculer.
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

    # Cache sans date_prefs : si une date actuelle est fournie ensuite, il est périmé
    recommander(1, arbre, prefs, CONCERTS, cache=cache, versionProg=1, datePrefs=None)
    assert cache.estValide(1, versionProgActuelle=1, datePrefsActuelle=100) is False

    # Cache daté à 100 : valide pour <= 100 ou None, périmé pour > 100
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

    # Profil Rock (sauf Garage rock) avec 15 min de trajet entre scènes
    resRock, scoreRock = recommander(1,
                                     arbre,
                                     PROFIL_ROCK,
                                     PROGRAMMATION_JOURNEE,
                                     cache=cache,
                                     versionProg=1,
                                     trajets=15)
    idsRock = listeIds(resRock)
    assert 5 not in idsRock  # Rock + Garage rock -> écarté par défaut
    assert 15 not in idsRock  # Garage punk -> hérite de Garage rock (-3) -> écarté
    assert scoreRock > 0
    for i in range(len(resRock) - 1):
        assert sontCompatibles(resRock[i], resRock[i + 1], trajet=15)

    # Sans écarter sur un genre négatif, le concert 5 devient candidat
    resRockSouple, _ = recommander(2, arbre, PROFIL_ROCK, PROGRAMMATION_JOURNEE, ecarterSiNegatif=False, trajets=15)
    assert 5 in listeIds(resRockSouple)

    # Profil Électro (sauf Techno)
    resElectro, _ = recommander(3, arbre, PROFIL_ELECTRO, PROGRAMMATION_JOURNEE, cache=cache, versionProg=1, trajets=15)
    idsElectro = listeIds(resElectro)
    assert 12 not in idsElectro  # Techno / Minimal techno -> écarté
    assert 14 in idsElectro  # House / Deep house après minuit
    assert 16 in idsElectro  # Électro / House jusqu'à 4h

    # Profil Rap (sauf Pop)
    resRap, _ = recommander(4, arbre, PROFIL_RAP, PROGRAMMATION_JOURNEE, cache=cache, versionProg=1, trajets=15)
    idsRap = listeIds(resRap)
    assert 2 not in idsRap  # Pop / Synth-pop -> écarté
    assert 9 not in idsRap  # New wave / Synth-pop -> écarté
    assert 13 in idsRap  # Hip-hop / Cloud rap après minuit

    # Profil sans préférence : propose un planning complet avec score neutre (0.05 par concert)
    resNeutre, scoreNeutre = recommander(5, arbre, PROFIL_SANS_PREFERENCE, PROGRAMMATION_JOURNEE, trajets=15)
    assert len(resNeutre) > 0
    assert scoreNeutre == round(0.05 * len(resNeutre), 4)

    # Fan de tout vs Refuse tout
    _, scoreFan = recommander(6, arbre, PROFIL_FAN_DE_TOUT, PROGRAMMATION_JOURNEE, trajets=15)
    resRefus, scoreRefus = recommander(7, arbre, PROFIL_REFUSE_TOUT, PROGRAMMATION_JOURNEE, trajets=15)
    assert scoreFan > scoreNeutre
    assert resRefus == []
    assert scoreRefus == 0.0
